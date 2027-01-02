# std.http

Tested programs for [std.http](../http.md). First, a server and a client in one program:

```
use std.crypto.x509
use std.http
use std.io
use std.net
use std.strings
use std.testing
use std.time

// Lets one in, so that the program ends.
Door := (of: &net.Listener, open: bool) {
    next := (&mut self) -> Option(Result(net.Stream, io.Error)) {
        not self.open => None
        self.open = False
        Some(self.of.accept())
    }
}
answer := (request: &http.ServerRequest) -> http.Response {
    (request.method, request.url.path()) is {
        (http.Get, "/") => http.Response.html("<h1>Hello</h1>")
        (http.Post, "/count") => request.body(1000) is {
            Ok(bytes) => http.Response.json("\{\"bytes\": {bytes.len()}\}")
            Err(why) => http.Response.plain("{why}", status = why.status())
        }
        (http.Get, "/old") => http.Response.redirect("/").expect("a place")
        _ => http.Response.plain("not found", status = 404)
    }
}
ask := (sys: &System, port: int) -> Result(str) {
    roots := x509.Roots.system(&sys.fs)?
    // This one asks nobody else.
    place := sys.net.only(&["127.0.0.1:{port}"])?
    client := http.Client.new(&place, &roots, &sys.random, &sys.clock)
    base := "http://127.0.0.1:{port}"
    page := client.get("{base}/old")?
    mut out := "{page.status} {page.url.path()} {str.from(&page.body(1000)?)}"
    headers := http.Headers.from(&[("accept", "application/json")]).expect("headers")
    for body in [http.Bytes("abc".bytes()), http.Body.from(testing.input("x".repeat(2000)))] {
        got := client.send(&http.Request(http.Post, "{base}/count", headers.copy(), body))?
        out = "{out}\n{got.status} {str.from(&got.body(1000)?)}"
    }
    Ok("{out}\n{client.get("https://example.org/") is Err(http.Io(why)) and why.kind == io.Outside}")
}
main := (sys: System) -> Result(()) {
    listener := sys.net.listen(0)?
    listener.set_timeout(Some(20 * time.second))?
    port := listener.port()?
    for said in sys.tasks.together(&[True, False], (side) -> Result(str) {
        not side => ask(&sys, port)
        http.Server(&sys.tasks, &sys.clock).run(Door(&listener, True), (one) { answer(one) })?
        Ok("")
    })? {
        text := said?
        if text != "" { sys.stdout.print("{text}") }
    }
    Ok(())
}
```
```output
200 / <h1>Hello</h1>
200 {"bytes": 3}
413 body: too long
True
```

Headers, and what is known of a method and a body:

```test
use std.http

test "headers" {
    mut all := http.Headers.new()
    all.push("Accept", "text/html") and all.push("X-One", "1") and all.push("x-one", "2")
    all.get("accept") == Some("text/html") and all.list("X-ONE") == ["1", "2"]
    all.set("x-one", "3") and all.len() == 2
    // This would be two headers.
    not all.push("x-two", "a\r\nx-three: b")
    all.remove("accept")
    not all.has("accept") and all.pairs() == [("x-one", "3")]
    http.Headers.from(&[("a name", "")]) is None
    _ = all.set("authorization", "Bearer 1234")
    all.str() == "x-one: 3\nauthorization: (hidden)"
}
test "methods and bodies" {
    http.Method.from("PURGE") == http.Other("PURGE") and http.Delete.str() == "DELETE"
    http.Put.is_idempotent() and not http.Post.is_idempotent()
    http.Bytes("abc".bytes()).len() == Some(3)
    http.BadMethod.str() == "the method is no token"
}
```

Dates, as `last-modified` and `if-modified-since` have them:

```test
use std.http

test "dates" {
    text := "Sun, 06 Nov 1994 08:49:37 GMT"
    http.print_date(784_111_777_000_000_000) == text
    http.parse_date(text) == Ok(784_111_777_000_000_000)
    http.parse_date("yesterday") is Err(_)
}
```

Both sides also work over a stream that is already there. [`testing.pipe`](../../testing.md#stand-ins) makes one in memory, and `testing.listener` lets a whole server run in a test:

```test
use std.http
use std.testing

Side := Asks | Serves

test "asking over a stream" {
    (here, there) := testing.pipe()
    there.write(&"HTTP/1.1 200 OK\r\ncontent-length: 2\r\n\r\nok".bytes())?
    answer := http.over(here, &testing.clock(0), &http.Request(http.Get, "http://a/b"))?
    answer.body(10)? == "ok".bytes()
    there.read(1000)? == "GET /b HTTP/1.1\r\nhost: a\r\nuser-agent: snacc\r\n\r\n".bytes()
}
test "a server and its client" {
    run := testing.tasks(1)
    door := testing.listener()
    server := http.Server(&run.tasks, &run.clock)
    for done in run.tasks.together(&[Asks, Serves], (side) -> Result(()) {
        side is {
            Asks => {
                got := http.over(door.dial()?, &run.clock, &http.Request(http.Get, "http://a/b"))?
                door.close()
                if got.body(10)? != "/b".bytes() { return Err("another answer") }
            }
            Serves => for one in door.incoming() {
                server.answer(one?, (request) { http.Response.plain(request.url.path()) })
            }
        }
        Ok(())
    })? { done? == () }
}
test "why it was refused" {
    http.TooLarge.status() == 431
    request := http.ServerRequest.from(http.Request(http.Post, "http://a/", body = http.Bytes([1, 2])))?
    request.body(1) is Err(why) and why.status() == 413
}
```

```test
use std.http

test "a type by the first bytes" {
    http.sniff(&"%PDF-1.7".bytes()) == Some("application/pdf")
    http.sniff(&[0, 1, 2]) == None
}
```
