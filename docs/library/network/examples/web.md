# std.http: routes, forms and cookies

Tested programs for [routes](../routes.md), [forms, cookies and WebSocket](../web.md). A handler is a function, so you can try it without a network:

```test
use std.http
use std.testing
use std.time

// Signs in, and keeps what somebody uploads.
site := () -> http.Router {
    http.Router.new([
        http.Route(http.Post, "/in", sign_in)
        http.Route(http.Get, "/me", (_, request, _) {
            request.headers.cookie("__Host-id") is {
                Some(id) => http.Response.plain(&id)
                None => http.Response.redirect("/in").expect("a place")
            }
        })
        http.Route(http.Post, "/photos/:year", (_, request, params) {
            http.Response.plain("{params.get("year").or("")}: {names(request).or("no form")}")
        })
    ])
}
sign_in := (_: &(), request: &http.ServerRequest, _: &http.Params) -> http.Response {
    http.Form.read(request, 1000) is {
        Ok(form) => {
            if form.get("word") != Some("open sesame") { return http.Response.plain("no", status = 403) }
            mut out := http.Response.redirect("/me").expect("a place")
            _ = out.headers.set_cookie!(&http.Cookie("__Host-id", "a1b2", age = Some(time.day)))
            out
        }
        Err(why) => http.Response.plain("{why}", status = why.status())
    }
}
names := (request: &http.ServerRequest) -> Result(str, http.FormError) {
    mut out := ""
    mut parts := http.Parts.from(request)?
    while parts.next!()? is Some(part) {
        if part.file is Some(file) { out = "{out}{file} {parts.body!(1_000_000)?.len()};" }
    }
    Ok(out)
}
asked := (request: http.Request) -> http.Response {
    site().answer(&(), &http.ServerRequest.from(request).ok().expect("a request"))
}
said := (answer: &http.Response) -> str {
    { answer.body is http.Bytes(bytes) => str.from(&bytes), "" }
}
test "signing in" {
    base := "http://localhost"
    asked(http.Request(http.Get, "{base}/me")).status == 303
    asked(http.Request.form("{base}/in", &[("word", "x")])).status == 403
    asked(http.Request(http.Post, "{base}/in")).status == 415
    asked(http.Request(http.Get, "{base}/in")).status == 405
    asked(http.Request(http.Get, "{base}/")).status == 404
    done := asked(http.Request.form("{base}/in", &[("word", "open sesame")]))
    done.headers.get("set-cookie") == Some("__Host-id=a1b2; Path=/; Max-Age=86400; Secure; HttpOnly; SameSite=Lax")
    headers := http.Headers.from(&[("cookie", "a=b; __Host-id=a1b2")]).expect("headers")
    headers.cookies().len() == 2
    said(&asked(http.Request(http.Get, "{base}/me", headers))) == "a1b2"
}
test "files" {
    photo := http.Section("photo", http.Bytes([1, 2, 3]), file = Some("../me.png"), kind = "image/png")
    note := http.Section("note", http.Bytes("hello".bytes()))
    sent := http.multipart("http://localhost/photos/2026", [note, photo], &testing.entropy(1))
    said(&asked(sent.expect("a request"))) == "2026: me.png 3;"
}
test "cookies" {
    http.Cookie("a b", "1").line() == None
    http.Cookie.gone("id").line() == Some("id=; Path=/; Max-Age=0; Secure; HttpOnly; SameSite=Lax")
    "{http.Cookie("id", "a1b2")}" == "id: (hidden)" and http.Lax.str() == "Lax"
}
```

A chat with itself, over one connection:

```
use std.crypto.x509
use std.http
use std.io
use std.net
use std.time

Door := (of: &net.Listener, open: bool) {
    next! := (&mut self) -> Option(Result(net.Stream, io.Error)) {
        not self.open => None
        self.open = False
        Some(self.of.accept())
    }
}
greet := (socket: &http.Socket) {
    while socket.read() is Ok(Some(http.Text(name))) {
        if socket.send(&http.Text("hello {name}")) is Err(_) { return }
    }
}
main := (sys: System) -> Result(()) {
    listener := sys.net.listen(0)?
    listener.set_timeout(Some(20 * time.second))?
    port := listener.port()?
    for said in sys.tasks.over(&[True, False], 2, (side) -> Result(str) {
        if side {
            server := http.Server(&sys.tasks, &sys.clock)
            server.run(Door(&listener, True), (request) { request.socket(greet, protocols = ["greet"]) })?
            return Ok("")
        }
        roots := x509.Roots.system(&sys.fs)?
        client := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
        socket := client.socket("ws://127.0.0.1:{port}/", protocols = ["greet"])?
        socket.send(&http.Text("Ada"))?
        answer := socket.read()?
        socket.close()
        _ = socket.read()
        Ok("{answer} {socket.protocol} {socket.closing().map((it) { it.code })}")
    }) {
        text := said?
        if text != "" { sys.stdout.print("{text}") }
    }
    Ok(())
}
```
```output
Some(Text("hello Ada")) Some("greet") Some(Some(1000))
```

A [store behind routes](../routes.md#state-and-errors) is the state of the router, so `main` and the tests share the routes:

```test
use std.http
use std.strings
use std.tasks
use std.testing

Names := tasks.Shared(List(str))

list := (names: &Names, _: &http.ServerRequest, _: &http.Params) -> http.Response {
    http.Response.plain(&names.get().join(" "))
}
add := (names: &Names, _: &http.ServerRequest, params: &http.Params) -> http.Response {
    names.change_with(params.get("name").or(""), (all, name) { all.push!(name) })
    http.Response.plain("", status = 201)
}
routes := () -> http.Router(Names) {
    http.Router.new([http.Route(http.Get, "/names", list), http.Route(http.Post, "/names/:name", add)])
}
serve := (sys: &System) -> Result(()) {
    names := sys.tasks.shared(["ada"])
    listener := sys.net.listen(8080)?
    api := routes()
    http.Server(&sys.tasks, &sys.clock).run(listener, (request) { api.answer(&names, request) })?
    Ok(())
}
test "a store behind the routes" {
    names := testing.tasks(1).tasks.shared(["ada"])
    request := http.ServerRequest.from(http.Request(http.Post, "http://a/names/bob"))?
    routes().answer(&names, &request).status == 201
    names.get() == ["ada", "bob"]
}
```
