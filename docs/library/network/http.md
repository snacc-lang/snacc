# std.http

An HTTP client and server, with and without TLS. It speaks HTTP/1.1 and HTTP/2 (RFC 9110, 9112, 9113). A connection uses HTTP/2 when both sides agree on it in the TLS handshake, and your program sees no difference.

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

See also [HTTP/3](http3.md), [routes](routes.md), [forms, cookies and WebSocket](web.md) and [files, events, rates and a client that stays](site.md).

## The client

`http.Client.new(&net, &roots, &random, &clock)` makes a client, which has `get(url)` and `send(&request)`. `snacc doc http` lists all of `std.http`, with what each does.

| Option | Default |
|---|---|
| `timeout`: nanoseconds for each wait (a connection, a head, a piece of a body) | 30 seconds |
| `redirects`: how many to follow. 0 returns them as answers | 10 |
| `oldest`: `tls.V13` refuses servers with only TLS 1.2 | `tls.V12` |

**A client reaches what its `Net` reaches**, also when a server redirects it. Give it `&sys.net.only(&["api.example.org:443"])?` for a service that you know, and `&sys.net.public()` for an address that a stranger wrote, so that nobody leads it to a service of this machine or of your network.

The answer is a `ClientResponse` with `status`, `headers` and `url`, the one after all redirects. **Any status is an answer, not an error.**

`body(most)` of an answer is the rest of its body, and `read(most)` a piece of it.

- Once a body is read, its connection is reused for the next request to the same origin. HTTP/2 takes many requests at once.
- A 303, and a 301 or 302 after a POST, continue with GET and no body. Others repeat the request. A body from a reader can only be sent once, so there the redirect is the answer.
- A redirect to another origin drops `authorization`, `cookie` and `proxy-authorization`. **It keeps all other headers, such as `x-api-key`**, as curl and Go do: use `redirects = 0` or a `Net` of `only` with those. One from `https` to `http` is an error.
- If a reused connection turns out to be closed, the request is sent again on another one, three times at most, if its method [can be repeated](#methods-and-bodies) and its body is no reader.
- A URL with a name or password in it is refused. Use the `authorization` header.

## The server

`http.Server(&tasks, &clock)` has `run` for a listener, `run_tls` for the same with TLS, and `answer` for one connection over any stream.

`run` ends with an error when the task is stopped, when the listener's timeout runs out, or when nobody could be let in for some time. **When the listener gives nobody anymore, it answers what was asked, closes a connection that is silent for a second, and ends without error.** Nobody holds it up by asking on: after the `grace` the next answer is the last one of its connection.

A handler gets a `&http.ServerRequest` with `method`, `url` and `headers`, `body(most)` and `read(most)` as on an answer, and `peer_addr()`, an `Option` of the client's address. `peer_certificates()` are those that the client showed, its own first, when the `tls.Server` has `clients`: `[0].names()` says who asks. **The host in `url` is what the client says, so it proves nothing.** When the client sent a whole URL, the header `host` is the one of that URL. The scheme is `https` when the client came over TLS, whatever it says: a whole URL with another one gets 421.

### Limits

The limits are always on.

| Option | Limits | Default |
|---|---|---|
| `connections` | open connections | 10,000, or half of the files the system allows if that is less |
| `workers` | connections worked on at once | 64 |
| `waiting` | tasks that wait for a client, for a body or for room for an answer. Never more than `connections` | 1,024 |
| `limits` | the size of a head, `http.Limits(size = 65_536, headers = 100)` | 65,536 bytes, 100 headers |
| `streams` | open requests on one HTTP/2 connection | 100 |
| `parallel` | how many of those are worked on at once | 16 |
| `resets` | how many more requests of one HTTP/2 connection can be given up or refused than are answered | 1,000 |
| `idle` | the wait for the next request | 60 seconds |
| `head` | the time for a whole head | 10 seconds |
| `body` | the time for each 16 KB of a body, both ways | 30 seconds |
| `grace` | how long those who go on talking stay once nobody comes in anymore, and the wait for the next [event](site.md#events) | 5 seconds |
| `unfinished` | bytes of incomplete [WebSocket](web.md#websocket) messages on the whole server | 64 MiB |

- **A silent connection holds no task** and takes 1 to 2 KB, about 5 KB with TLS. When all places are taken, or the system has no room, the one silent the longest is closed, but never a WebSocket.
- A worker is a connection with a request or a WebSocket of `request.socket`, not one whose handshake, head or frame is incomplete. Each has a task, which starts when all others are busy. An answer that takes long to make, such as a large packed file, lets others go first every 10 ms. **No client gets more than its turn.** After `resets` requests that it gave up, an HTTP/2 connection ends with `ENHANCE_YOUR_CALM`. One that sends without a pause, even pings, lets others have its worker every 10 ms. The lines around the chunks of a body can take 16 KB more than the chunks pay for (16 bytes and twice their size each).
- **A task that waits for its client is no worker for that long**, and another one takes its place. It keeps its stack, about 70 KB, so at most `waiting` do that. One address, or one /64 of IPv6, never has more of them than are left: half when it is alone, less when others wait too. Whoever would need more gets an `io.Busy` from `body` or `read`, or its answer is cut off. Raise `waiting` behind a proxy that does not buffer, since all clients have its address then. A connection that is over also waits up to a second for the client to close it, without any task.
- An incomplete head holds up to `limits.size` bytes. The client is told about `streams`, and more are refused. Those that wait for their turn have up to 4 x `limits.size` bytes of headers together, or are refused so that the client asks again. Of bodies a connection holds 1 MiB.
- The first request has at least `head` to arrive, even with a shorter `idle`. A ping does not count as a request.
- Of the `connections` one address has at most half for WebSockets, less when others have some too. One more is closed with 1013. When all messages together go over `unfinished`, a client that has more than its part of it, `unfinished` / `connections`, is closed with 1013.

`talk = Some((socket, said) { .. })` hears of the [WebSockets](web.md#websocket) of `request.upgrade`.

`served = Some((one: &http.Served) { .. })` hears of each sent answer, for a log: `peer`, `method`, `target`, `status`, `size` (body bytes sent), `time` in nanoseconds, and `is_whole`. That includes answers no handler saw, such as a 400.

### Requests

- The body is read when the handler reads it, and a client that waits with `expect: 100-continue` is told then.
- The answer does not wait for what a handler leaves unread. The connection ends if that is more than 65,536 bytes, or does not arrive within a second.
- The server sets `date`, `content-length` and `transfer-encoding`. A length in your headers is ignored, and a `date` of yours is kept.
- A request that two programs could read differently gets a 400 and the connection ends: two `content-length`, or one beside `transfer-encoding`, two hosts, a space before a colon, folded lines. In HTTP/2 only that request ends.
- A panic in a handler ends the program.

### Responses

`http.Response(status, headers, body)` is what a handler returns. `Response.plain`, `.html`, `.json` and `.redirect` make the usual ones.

## Methods and bodies

The methods are `http.Get`, `Head`, `Post`, `Put`, `Delete`, `Options`, `Patch` and `http.Other("PURGE")`. `Method.from(name)` reads one. `method.is_idempotent()` says whether sending it twice does the same as once.

A body is `http.Bytes(bytes)`, or `http.Body.from(reader, len = ..)`, which is read while it is sent. `body.len()` is the length when known.

- Without `len`, it is sent in chunks.
- With `len`, that many bytes are sent, whatever follows them, so a file can grow meanwhile. A reader that ends early ends the connection.

## Headers

`http.Headers.from(&[("accept", "text/html")])` makes headers, and `Headers.new()` none. `from` returns `None` when a name is no token or a value could end its line.

`get`, `list` and `has` read them, and `push`, `set` and `remove` change them. Names ignore case. `str()` **hides the values of `authorization`, `cookie`, `proxy-authorization` and `set-cookie`**.

`http.print_date(moment)` formats nanoseconds since 1970 as a header date such as `last-modified`. `http.parse_date(text)` reads all three forms of RFC 9110, as a `Result(int, mismatch.Error)` of `std.strings.mismatch`.

## Errors

An `http.Error` says what it is with `str()`. It and an `http.Fault` have the `status()` that a server answers with, such as 413 for a body that is too long and 408 for one that takes too long.

`http.Io` is a connection that failed, or a `Net` that [does not reach that place](net.md#a-part-of-the-network), which is `io.Outside`.

`http.Transport` is what `over` and `answer` need from a stream.

## Example

Tested programs for the client, the server and headers are in [examples/http.md](examples/http.md). How to name the type of a client, and to serve beside other work, is in the [guide](../../guide/network.md).
