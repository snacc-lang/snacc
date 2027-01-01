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
    sent := client.send(&http.Request(http.Post, "https://example.org/in", headers, http.Bytes("\{\"a\": 1\}".bytes())))?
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

A handler can use what stands around it, such as a store. Then the routes are made there too, since [such a function can't be returned](../language/functions.md#surrounding-names):

```parts
use std.http

main := (sys: System) -> Result(()) {
    visits := sys.tasks.shared(0)
    routes := http.Router.new([http.Route(http.Get, "/", (_request, _params) { http.Response.plain("{visits.change((n) { n += 1, n.copy() })}") })])
    http.Server(&sys.tasks, &sys.clock).run(sys.net.listen(8080)?, (request) { routes.answer(request) })?
    Ok(())
}
```

A function or a record that takes a client names its two parameters, which `Client.new` fills from what it is given:

```parts
use std.http
use std.random
use std.time

Api(R: random.Source, C: time.Clock) := (client: &http.Client(R, C), base: str)

status(R: random.Source, C: time.Clock) := (api: &Api(R, C)) -> Result(int) {
    Ok(api.client.get(&api.base)?.status)
}
```

`run` takes its door, so a program that does something beside serving lends the listener with `incoming()`, and gives each side a task:

```parts
use std.http
use std.net
use std.tasks
use std.time

Job := Serves | Ticks

both := (all: &tasks.Tasks, clock: &time.Clock, listener: &net.Listener) -> Result(()) {
    for done in all.over(&[Serves, Ticks], 2, (job) -> Result(()) {
        job is {
            Serves => http.Server(all, clock).run(listener.incoming(), (_request) {
                http.Response.plain("hello")
            })?
            Ticks => while { clock.sleep(time.second)? }
        }
        Ok(())
    }) { done? }
    Ok(())
}
```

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
    site().answer(&http.ServerRequest.from(http.Request(http.Get, url)).ok().expect("a request")).status
}
test "routes" {
    asked("http://localhost/hello/ada") == 200
    asked("http://localhost/nothing") == 404
}
```

A test has no network, so a program that asks a server takes what does the asking as an [interface](../language/interfaces.md). The program hands it a client, and a test a handler:

```test
use std.http

Source := interface { get: (&self, url: &str) -> Result(str) }

// What a test hands over: the handler answers, and nothing is sent.
Direct := (name: str) {
    get := (&self, url: &str) -> Result(str) {
        request := http.ServerRequest.from(http.Request(http.Get, url))?
        asked := request.url.param("name").or("")
        answer := http.Response.plain("{self.name} {asked}")
        Bytes(bytes) := answer.body.copy() else => return Err("no body")
        Ok(str.from(&bytes))
    }
}
greeting(S: Source) := (from: &S) -> Result(str) { from.get("http://localhost/?name=ada") }

test "without a network" {
    greeting(&Direct("hello")) is Ok(text) and text == "hello ada"
}
```

A TCP server gives each connection a task, with `for done in sys.tasks.from(listener, 64, (stream) { .. }) { done? }`, as [chat.sn](../../examples/small/chat.sn) does. For plain TCP, UDP and Unix sockets see [net](../library/network/net.md) and [sockets](../library/network/sockets.md), for many streams over one connection [QUIC](../library/network/quic.md).
