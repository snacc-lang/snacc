# Network

## An HTTP request
The client wants what it uses: the network, the certificates of the system, randomness and a clock. It follows redirects and reuses connections.

```parts
use std.crypto.x509
use std.http

main := (sys: System) -> Result(()) {
    roots := x509.Roots.system(&sys.fs)?
    client := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
    page := client.get("https://example.org/")?
    sys.stdout.print("{page.status} {str.from(&page.body(1_000_000)?)}")
    Ok(())
}
```

`body` takes the most bytes that you accept. For a POST with JSON:

```parts
use std.crypto.x509
use std.http

main := (sys: System) -> Result(()) {
    roots := x509.Roots.system(&sys.fs)?
    client := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
    mut headers := http.Headers.new()
    _ = headers.set!("content-type", "application/json")
    body := http.Bytes("\{\"a\": 1\}".bytes())
    sent := client.send(&http.Request(http.Post, "https://example.org/in", headers, body))?
    sys.stdout.print("{sent.status}")
    Ok(())
}
```

Timeouts, limits on where a client may go, HTTP/2 and streams: [http](../library/network/http.md).

## A web server
Routes are a list, a handler is a function from a request to a response. `snacc run server.sn`, then `curl http://127.0.0.1:8080/hello/ada`.

```parts
use std.http
use std.net

site := () -> http.Router {
    http.Router.new([
        http.Route(http.Get, "/", (_request, _params) { http.Response.html("<h1>Hello</h1>") })
        http.Route(http.Get, "/hello/:name", (_request, params) {
            http.Response.plain("hello {params.get("name").or("")}")
        })
    ])
}

main := (sys: System) -> Result(()) {
    listener := sys.net.listen(8080)?
    routes := site()
    http.Server(&sys.tasks, &sys.clock).run(listener, (request) { routes.answer(request) })?
    Ok(())
}
```

`listen(8080)` is reached from this machine only, and `listen(8080, address = "0.0.0.0")` from all. The server has limits for what a stranger can send. Forms, cookies and WebSocket: [web](../library/network/web.md).

A router answers without a network, so a test needs no port:

```test
use std.http

site := () -> http.Router {
    http.Router.new([
        http.Route(http.Get, "/hello/:name", (_request, params) {
            http.Response.plain("hello {params.get("name").or("")}")
        })
    ])
}
asked := (url: str) -> int {
    request := http.ServerRequest.from(http.Request(http.Get, url)).ok().expect("a request")
    site().answer(&request).status
}
test "routes" {
    asked("http://localhost/hello/ada") == 200
    asked("http://localhost/nothing") == 404
}
```

A TCP server gives each connection a task, with `for done in sys.tasks.from(listener, 64, (stream) { .. }) { done? }`, as [chat.sn](../../examples/small/chat.sn) does. For plain TCP, UDP and Unix sockets see [system](../library/network/net.md) and [sockets](../library/network/sockets.md), for many streams over one connection [QUIC](../library/network/quic.md).
