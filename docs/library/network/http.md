# std.http

HTTP/1.1 and HTTP/2, RFC 9110, 9112 and 9113: a client and a server, with and without TLS. A connection has HTTP/2 when both sides agree on it in the handshake of TLS, and a program sees no difference.

```
use std.crypto.x509
use std.http

page := (sys: &System) -> Result(str) {
    roots := x509.Roots.system(&sys.fs)?
    client := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
    answer := client.get("https://example.org/")?
    Ok("{answer.status} {str.from(&answer.body(1_000_000)?)}")
}
serve := (sys: &System) -> Result(()) {
    server := http.Server(&sys.tasks, &sys.clock)
    server.run(sys.net.listen(8080)?, (request) {
        request.url.path() is {
            "/" => http.Response.plain("hello")
            _ => http.Response.plain("not found", status = 404)
        }
    })?
    Ok(())
}
```

## The client

| `http.Client` | |
|---|---|
| `Client.new(&net, &roots, &random, &clock, ..)` | one that keeps its connections and uses them again, from several tasks at once too. `roots` say [whom to trust](x509.md) |
| `client.get(url)` | asks with GET |
| `client.send(&request)` | asks with `http.Request(method, url, headers, body)`, of which the last two can be left out |
| `client.only(&hosts)` | one that asks nobody but these hosts, also when a redirect leads elsewhere |
| `http.over(stream, &clock, &request)` | asks once over a stream that is already there, with HTTP/1.1 |

| Can be left out | |
|---|---|
| `timeout` | for each wait, in nanoseconds: for a connection, for a head, for a piece of a body. 30 seconds |
| `redirects` | how many are followed, 10. With 0 they are answers like others |
| `oldest` | `tls.V13` refuses servers that have only TLS 1.2 |

What comes back is a `ClientResponse` with `status`, `headers` and `url`, the one after all redirects. **Any status is an answer and no error.**

| On an answer | |
|---|---|
| `body(most)` | all that is left of the body. One of more than `most` bytes is an error |
| `read(most)` | a piece of it, and none at the end, so all of [`std.io`](../system/io.md) works with it |

- Once all of a body was read, its connection is used for the next request to the same origin. With HTTP/2 one connection takes many requests at once.
- A redirect with 303, and one with 301 or 302 after a POST, asks with GET and without the body. Others ask the same again, but a body from a reader can be sent only once, so there the redirect is the answer.
- A redirect to another origin leaves out `authorization`, `cookie` and `proxy-authorization`. One from `https` to `http` is an error.
- When a kept connection turns out to be closed, the request is sent again on another one, if its method [can be repeated](#methods-and-bodies) and its body is no reader.
- A URL with a name or a password in it is refused. They belong into the header `authorization`.

## The server

| `http.Server(&tasks, &clock, ..)` | |
|---|---|
| `server.run(door, (request) { .. })` | answers who comes through the door, such as a `net.Listener`. It ends with an error when the task is stopped, the door has a timeout that ran out, or for some time nobody could be let in. **When the door gives nobody any more, it goes on with who is there, closes a connection that is silent for a second, and ends well** |
| `server.run_tls(door, &secure, (request) { .. })` | the same with a [`tls.Server`](tls.md). One with `protocols = ["h2", "http/1.1"]` answers HTTP/2 too |
| `server.answer(stream, (request) { .. })` | answers one connection, over any stream |

The limits are always there:

| Can be left out | |
|---|---|
| `connections` | how many can be open. Half of what the system lets the program open, and 10,000 at most. **One that is silent holds no task and takes 1 to 2 KB, or about 5 KB with TLS.** Once all places are taken, or the system has no room, the one that is silent for the longest time is closed |
| `workers` | how many of them are worked on at once, 64: those with a request or a WebSocket, but not those whose handshake, head or frame is not whole yet. Each has a task, which comes when all others are busy |
| `size`, `headers` | how large a head can be, 65,536 bytes with 100 headers |
| `streams` | how many requests can be open on one connection of HTTP/2, 100. The client is told, and more are refused. Each can hold `size` bytes of headers, so all together take `workers` x `streams` x `size` at most, 400 MB when nothing is said |
| `parallel` | how many of those are worked on at once, 16. The others wait for their turn |
| `idle` | how long to wait for the next request, 60 seconds, and for the first one at least `head`. A ping does not count as one |
| `head` | how long all of a head can take, 10 seconds. One that is not whole yet holds no task, and up to `size` bytes |
| `body` | how long each 16 KB of a body can take, in both directions, 30 seconds |
| `grace` | how long an answer of [events](site.md#events) has for its next one once nobody comes in any more, 5 seconds |
| `served` | `Some((one: &http.Served) { .. })`, which hears of each answer once it is sent, for a log: `peer`, `method`, `target`, `status`, `size`, how much of the body went out, `time` in nanoseconds, and `is_whole`. Also of those that no handler saw, such as 400 |

A handler gets a `&http.ServerRequest` with `method`, `url` and `headers`, with `body(most)` and `read(most)` like an answer has them, and with `peer()`, an `Option` of the address that it came from. **The host in `url` is what the client says**, so it proves nothing.

- The body is read when the handler reads it, and who waits with `expect: 100-continue` is told then. The connection ends when a handler leaves more than 65,536 bytes unread, or what it left does not come within a second.
- `date`, `content-length` and `transfer-encoding` are set by the server. The length in the headers of a response is not used.
- What two programs could read in two ways gets 400 and the connection ends: `content-length` twice or beside `transfer-encoding`, two hosts, a blank in front of a colon, lines that go on in the next one. In HTTP/2 only that request ends.
- A panic in a handler ends the program, like any other.

| `http.Response(status, headers, body)` | |
|---|---|
| `Response.plain(text)`, `.html(text)`, `.json(text)` | one with this body and its `content-type`. `status = 404` gives another status than 200 |
| `Response.redirect(to)` | to another place, with 303 or the `status` that is given. `None` when `to` has bytes that no header can have |

A `status` below 200 or above 999 panics.

## Methods and bodies
`http.Get`, `Head`, `Post`, `Put`, `Delete`, `Options`, `Patch` and `http.Other("PURGE")`. `Method.from(name)` reads one, and `method.is_idempotent()` says whether sending it twice does the same as once.

A body is `http.Bytes(bytes)`, or `http.Body.from(reader, len = ..)`, which is read while it is sent. Without a length it goes out in chunks. With one so many bytes are sent, whatever comes behind them, so a file can grow meanwhile. A reader that ends before that ends the connection. `body.len()` is the length when it is known.

## Headers
`http.Headers.of(&[("accept", "text/html")])` makes them, and `Headers.new()` makes none. `of` is `None` when a name is no token or a value could end its line.

| On `Headers` | |
|---|---|
| `get(name)`, `list(name)`, `has(name)` | the first value, all of them, whether there is one. Large and small letters are the same |
| `push!(name, value)` | adds one behind the others. False for one that cannot be sent |
| `set!(name, value)` | the same, in the place of all with this name |
| `remove!(name)` | takes out all with this name |
| `pairs()`, `len()` | all of them, in their order, with names in small letters |
| `str()` | a line for each, **without the values of `authorization`, `cookie`, `proxy-authorization` and `set-cookie`** |

`http.print_date(moment)` is the date of a header such as `last-modified`, of nanoseconds since 1970, and `http.parse_date(text)` reads one in all three forms that RFC 9110 has, as an `Option(int)`.

## Errors
`http.Error` is one of `BadUrl(why)`, `Outside(host)`, `BadMethod`, `Io(error)`, `Tls(error)`, `Malformed(why)` for what is no HTTP, `Cut` for a connection that ended before an answer, `Redirects`, `Downgrade(url)`, `BadProtocol` for a subprotocol nobody asked for, and `NoSocket(status)` when a server wants no WebSocket. Each says what it is with `str()`, and an `http.Fault` has the `status()` that a server answers with.

`http.Transport` is what `over` and `answer` need of a stream.

What stands around this, for a site and for a client that stays, is on [its own page](site.md).
