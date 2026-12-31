# A site, and a client that stays

What stands around the connections of [`std.http`](http.md), in the same module. Each is a function around a handler, or a value that a handler asks. [Examples](examples/site.md).

```
use std.fs
use std.http

handler := (request: &http.ServerRequest, files: &http.Files(fs.Dir)) -> http.Response {
    http.secured(request, files.answer(request))
}
```

## Files
`http.Files(dir, hidden = False, index = "index.html", cache = "no-cache")` serves what is below `dir`, a `fs.Reader`.

| | |
|---|---|
| `answer(&request)` | GET and HEAD of a file, a directory by its `index`, and one without a slash by a 301. 404 for what is not there, 405 for another method |
| `path(&url)` | the path below `dir`, `"."` for `dir`, and None for what is never served: `..`, a `/` or `\` in a part, a name with a dot in front unless `hidden` |
| `send(&request, path, &stat)` | one file, for a program that decides itself what a directory is |
| `http.refused(&error)` | 403, 503 or 404 for what a file system refused |

A link that leads out of `dir` is refused by `dir`. `send` gives:

- `content-type` by the name, as `http.media_type(path)` says it (`http.sniff(&bytes)` guesses one from the first bytes, for what has no name, and `Files` never does), and `x-content-type-options: nosniff`.
- `etag` and `last-modified`, and 304 or 412 when a precondition says so (RFC 9110, 13.2.2).
- `range` for GET (14.2): 206 with one part, or `multipart/byteranges` with several, 416 when there is none of it, and all of it for a header that cannot be read, asks for more than 16 parts or for more bytes than there are.
- Text of 1400 bytes or more packed with `zstd` or `gzip` as `accept-encoding` says, while it is read, so of any size.

## Answers
| | |
|---|---|
| `http.packed(&request, response)` | the answer with its body packed as the client takes it, when `http.is_packable(kind)` holds for its `content-type`. A reader is packed while it is sent. An `etag` gets the name of the coding |
| `http.fresh(&request, response)` | 304 for a GET that the client has already, by `etag` and `last-modified`. A body of bytes without an `etag` gets `http.tag_of(bytes)`. **After `packed`** |
| `http.precondition(&request, tag = .., modified = ..)` | before something is changed: what to answer when `if-match` and the others do not hold, else None |
| `http.secured(&request, response)` | adds `x-content-type-options`, `x-frame-options`, `referrer-policy`, `cross-origin-opener-policy`, a `content-security-policy` without frames and plugins, and over TLS `strict-transport-security`. What the answer says itself stays |

Brotli is not offered, since std has none.

## Events
`http.events(source)` answers with server-sent events for as long as `source.next()`, an `http.EventSource`, gives an `http.Event(data, name = "", id = "", retry = None)`. `next` can wait for one. An event with nothing in it is a comment, which keeps the connection busy. **The answer takes one of the server's connections for as long as it lasts**, and holds no borrow, since it outlives the handler. A server has at most `count - 1` of them at once, so that one place is left to hear that it shall end, and says 503 to the next one. Once its door gives nobody any more, such an answer ends with its next event, and one that has none within `grace`, 5 seconds, is stopped: a wait in `next` then fails, as in any [task](../concurrency/tasks.md) that is stopped.

## Who and how often
| | |
|---|---|
| `http.Login.basic(realm, "name:password")`, `.bearer(realm, token)` | RFC 7617 and 6750, compared as hashes in constant time |
| `login.answer(&request, by)` | what `by` answers, else 401 with `www-authenticate`. Also `lets_in(&headers)` and `refusal()` |
| `http.Cors(origins, methods, headers, exposed, credentials, age)` | `cors.answer(&request, by)` answers preflights and says who may read. It keeps nobody out |
| `http.Rate.new(&clock, count, per = time.second, burst = .., keys = 10_000)` | `rate.take(key)` gives None, or how long to wait. `rate.wait(key = "")` waits that long, also for what is no request: so many calls in a second. `rate.answer(&request, by)` counts by the address and says 429 with `retry-after` |

## A log
`http.log(&logger, served)` writes what [`served`](http.md#the-server) of a server says as one line of [`std.log`](../terminal/log.md).

## A client that stays
Each of these gives a client like the one it is asked of:

| On a `Client` | |
|---|---|
| `timed(http.Timeouts(connect, head, body))` | a wait of its own for each part, 30 seconds where nothing is said |
| `via("http://name:password@host:3128")` | asks through a proxy. TLS goes through a tunnel (CONNECT), which the proxy cannot read |
| `keeping(&jar)` | keeps cookies in an `http.Jar.new()` and sends them back, also along redirects. As RFC 6265bis says: an answer without TLS changes no `Secure` cookie, `__Host-` and `__Secure-` are held to their word, 400 days at most, 50 of a domain and 3000 in all, of which those that go without TLS go first. **There is no list of public suffixes**: a `domain` of one label or of an address holds for that host alone, and others like `co.uk` are taken |
| `retried(&request, http.Retry(attempts = 3, wait = .., most = ..))` | `send` again after a lost connection, 429, 502, 503 and 504, with pauses that double, or what `retry-after` says. Only what can be sent twice |

| On an answer | |
|---|---|
| `copy(&to, most = .., progress = ..)` | the body into a writer while it comes. `progress` hears how much is there and how much there will be |
| `download(&dir, path, most = .., progress = ..)` | the body of a 200 as a file, which appears once it is whole. Else `http.Status` |

A form with files goes out with [`http.multipart`](web.md#forms).

## std.http: a server that ends well

A line for each request, and an end that lets the answers under way finish. Once the door is closed it gives nobody any more:

```
use std.crypto.x509
use std.http
use std.io
use std.net
use std.tasks
use std.time

Door := (of: &net.Listener, is_closed: &tasks.Shared(bool)) {
    next! := (&mut self) -> Option(Result(net.Stream, io.Error)) {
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
    for done in sys.tasks.over(&[True, False], 2, (is_server) -> Result(()) {
        if is_server {
            server.run(Door(&listener, &is_closed), (request) {
                // It is closed while this one is answered.
                is_closed.change((it) { it = True })
                http.Response.plain("hello {request.peer() is Some(_)}")
            })?
            return Ok(())
        }
        roots := x509.Roots.system(&sys.fs)?
        client := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
        _ = client.get("http://127.0.0.1:{port}/a")?.body(100)?
        Ok(())
    }) { done? }
    Ok(())
}
```
```output
127.0.0.1 GET /a 200 10 True
```
