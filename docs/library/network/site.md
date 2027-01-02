# A site, and a client that stays

Serve files, compress and protect answers, send events, and keep cookies or retry in a client. All of it is part of [`std.http`](http.md). Each is a function around a handler, or a value a handler asks.

```
use std.fs
use std.http

handler := (request: &http.ServerRequest, files: &http.Files(fs.Dir)) -> http.Response {
    http.secured(request, files.answer(request))
}
```

## Files

`http.Files(dir, hidden = False, index = "index.html", cache = "no-cache")` serves what is below `dir`, an `fs.Reader`.

| Function | Does |
|---|---|
| `answer(&request)` | answers GET and HEAD with a file |
| `path(&url)` | the path below `dir`, `"."` for `dir` itself, and None for what is never served |
| `send(&request, path, &stat)` | sends one file, if you decide yourself what a directory is |
| `http.refused(&error)` | 403, 503 or 404 for what the file system refused |

`answer` serves a directory by its `index`, redirects one without a trailing slash with 301, returns 404 for what is missing and 405 for other methods. Never served are `..`, a `/` or `\` in a part, and names starting with a dot unless `hidden`. `dir` refuses a link that leads out.

`send` sets or handles:

- `content-type` by name, as `http.media_type(path)` says, and `x-content-type-options: nosniff`. `http.sniff(&bytes)` guesses a type from the first bytes, for what has no name; `Files` never does.
- `etag` and `last-modified`, with 304 or 412 when a precondition says so (RFC 9110, 13.2.2).
- `range` for GET (14.2): 206 with one part, or `multipart/byteranges` for several, and 416 when none exists. A header that cannot be read, asks for more than 16 parts or for more bytes than there are, gets the whole file.
- Text of 1400 bytes or more, compressed with `zstd` or `gzip` as `accept-encoding` says. It is compressed while read, so any size works.

## Answers

| Function | Does |
|---|---|
| `http.packed(&request, response)` | compresses the body as the client accepts it, when `http.is_packable(kind)` holds for its `content-type`. A reader is compressed while sent. An `etag` gets the name of the coding |
| `http.fresh(&request, response)` | 304 for a GET the client already has, by `etag` and `last-modified`. A byte body without an `etag` gets `http.tag_of(bytes)`. **Call it after `packed`** |
| `http.precondition(&request, tag = .., modified = ..)` | before you change something: the answer to give when `if-match` and the others fail, else None |
| `http.secured(&request, response)` | adds security headers. Headers the answer already has stay |

`secured` adds `x-content-type-options`, `x-frame-options`, `referrer-policy`, `cross-origin-opener-policy`, a `content-security-policy` without frames and plugins, and over TLS `strict-transport-security`.

Brotli is not offered, since std has none.

## Events

`http.events(source)` answers with server-sent events for as long as `source.next()`, an `http.EventSource`, returns an `http.Event(data, name = "", id = "", retry = None)`. Each listener has a source of its own.

- `next` takes `&self`, and the source holds no reference. What changes from one call to the next is in a [`tasks.Shared`](../concurrency/tasks.md#tasksshared), and what it shares with the rest of the program in an `Rc`.
- `next` can wait for an event. An empty event is a comment, which keeps the connection busy.
- **The answer holds one of the server's [`workers`](http.md#limits) while it lasts.** A server has at most `workers - 1` of them at once, 63 by default, and one address at most half of those. The next gets a 503. Behind a proxy all have its address, so give the server more `workers` there. When all listeners hear the same, use a topic. One that leaves gives its place back within a second, also while `next` waits.
- It holds no borrow, since it outlives the handler.
- Once the listener gives nobody anymore, it ends with its next event. One with no event within `grace` (5 seconds) is stopped: a wait in `next` fails, as in any stopped [task](../concurrency/tasks.md).

### A topic

A topic is for events that many hear. The handler answers with `request.listen(&topic)`, and whoever has news calls `topic.send(&event)`, from any task. `topic.len()` says how many listen.

- **Over HTTP/1.1 a listener holds no task and no worker**, like a silent connection: about 1 KB of the program's memory, 3 KB with TLS, and the system's socket. Over HTTP/2 and HTTP/3 it has the task of its request, with the limits of `http.events`.
- `send` waits for nobody. Who reads slowly gets the events later, however large they are, and all who wait for one share it. **A listener that is 64 events behind is let go**, and so is one over HTTP/1.1 that took nothing of them for `idle`. A browser then connects again.
- `topic.close()` ends the answers, each behind what was sent before. Who asks to listen after that gets a 204, and a browser does not come again. A topic that is only dropped ends nobody's answer.
- One that has heard nothing for `idle` gets a comment, which finds out who is gone. `served` hears of the answer when it begins, with a `size` of 0.
- Of the `connections` one address has at most half for listeners and WebSockets together. The next gets a 503. [An example](examples/topic.md) is a server that says what is posted to it.

## Who and how often

| Function | Does |
|---|---|
| `http.Login.basic(realm, "name:password")`, `.bearer(realm, token)` | a login (RFC 7617 and 6750), compared as hashes in constant time |
| `login.answer(&request, by)` | what `by` answers, else 401 with `www-authenticate`. Also `lets_in(&headers)` and `refusal()` |
| `http.Cors(origins, methods, headers, exposed, credentials, age)` | `cors.answer(&request, by)` answers preflights and says who may read. It keeps nobody out |
| `http.Rate.new(&clock, count, per = time.second, burst = .., keys = 10_000)` | a rate limit |

On a `Rate`:

- `rate.take(key)` returns None, or how long to wait.
- `rate.wait(key = "")` waits that long, also for what is no request, such as so many calls a second.
- `rate.answer(&request, by)` counts by address, and by network of 64 bits for IPv6, where one owner has all of those addresses. It says 429 with `retry-after`.

## A log

`http.log(&logger, served)` writes what [`served`](http.md#limits) says as one line of [`std.log`](../terminal/log.md).

## A client that stays

Each of these returns a client like the one it is called on:

| On a `Client` | |
|---|---|
| `timed(http.Timeouts(connect, head, body, whole))` | a timeout for each part, 30 seconds where unset, and with `whole` one for all of it: redirects, `retry` and reading the body too. Without it a server can go on for as long as it says something in time |
| `via("http://name:password@host:3128")` | goes through a proxy. TLS goes through a tunnel (CONNECT), which the proxy cannot read |
| `keeping(&jar)` | keeps cookies in an `http.Jar.new()` and sends them back, also along redirects |
| `send(&request, retry = Some(http.Retry(attempts = 3, wait = .., most = ..)))` | sends again after a lost connection, 429, 502, 503 and 504, waiting twice as long each time, or as `retry-after` says. Only for what can be sent twice |

The jar follows RFC 6265bis: an answer without TLS changes no `Secure` cookie, `__Host-` and `__Secure-` rules hold, cookies last 400 days at most, 50 per domain and 3000 in all, of which those sent without TLS go first. **A cookie goes back only to the host that sent it.** Nothing here knows that `co.uk` is not one site, so say which domains share theirs: `http.Jar.new(["example.org"])` lets all hosts below `example.org` do it.

| On an answer | |
|---|---|
| `copy(&to, most = .., progress = ..)` | writes the body into a writer as it arrives. `progress` hears how much has come and how much there will be. 16 KB that take longer than the `body` timeout are `io.TimedOut` here and in `body(most)`, while `read` can wait for news that come now and then |
| `download(&dir, path, most = .., progress = ..)` | saves the body of a 200 as a file, which appears once complete. Else `http.Status` |

To send a form with files, use [`http.multipart`](web.md#file-uploads).

## std.http: a server that ends well

This logs each request and lets the answers under way finish. Once the listener is closed, it gives nobody anymore:

```
use std.crypto.x509
use std.http
use std.io
use std.net
use std.tasks
use std.time

Door := (of: &net.Listener, is_closed: &tasks.Shared(bool)) {
    next := (&mut self) -> Option(Result(net.Stream, io.Error)) {
        while not self.is_closed.get() {
            came := self.of.accept()
            if came is Err(why) and why.kind == io.TimedOut { continue }
            return Some(came)
        }
        None
    }
}
main := (sys: System) -> Result(()) {
    listener := sys.net.listen(0)?
    listener.set_timeout(Some(50 * time.millisecond))?
    port := listener.port()?
    is_closed := sys.tasks.shared(False)
    server := http.Server(&sys.tasks, &sys.clock, served = Some((one: &http.Served) {
        host := one.peer.map((it) { it.host.copy() }).or("-")
        sys.stdout.print("{host} {one.method} {one.target} {one.status} {one.size} {one.is_whole}")
    }))
    for done in sys.tasks.together(&[True, False], (is_server) -> Result(()) {
        if is_server {
            server.run(Door(&listener, &is_closed), (request) {
                // It is closed while this one is answered.
                is_closed.change((it) { it = True })
                http.Response.plain("hello {request.peer_addr() is Some(_)}")
            })?
            return Ok(())
        }
        roots := x509.Roots.system(&sys.fs)?
        client := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
        _ = client.get("http://127.0.0.1:{port}/a")?.body(100)?
        Ok(())
    })? { done? }
    Ok(())
}
```
```output
127.0.0.1 GET /a 200 10 True
```

## Example

Tests for files, answers and logins, and a server with a client that keeps cookies, are in [examples/site.md](examples/site.md).
