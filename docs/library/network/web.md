# Routes, forms, cookies and WebSocket

What a web app needs on top of [`std.http`](http.md), in the same module.

## Routes

```
use std.http

answer := (request: &http.ServerRequest, router: &http.Router) -> http.Response { router.answer(request) }
routes := () -> http.Router {
    http.Router.new([
        http.Route(http.Get, "/", (_request, _params) { http.Response.plain("hello") })
        http.Route(http.Get, "/users/:id", (_request, params) { http.Response.plain(&params.get("id").or("")) })
        http.Route(http.Get, "/files/*path", (_request, params) { http.Response.plain(&params.get("path").or("")) })
    ])
}
```

| Function | Returns |
|---|---|
| `http.Router.new(routes)` | a router. It panics for a path it cannot read, or two routes that mean the same |
| `router.answer(&request)` | the handler's answer. 404 without a matching path, 405 with `allow` for another method |
| `router.find(&request)` | the same, with `None` instead of 404 |
| `params.get(name)` | `Option(str)`, the value in place of a name, unescaped. `None` when the route has no such name |

- `:id` matches one non-empty part between slashes. `*path` at the end matches all that is left. `/files/*path` matches `/files/` with an empty value, but not `/files`.
- **A word wins over a `:name`, and that over a `*name`, from left to right.** The order of the list does not matter.
- `/a` and `/a/` are different paths. A GET route answers HEAD too, unless the path has its own HEAD route.
- A path with `.` or `..` has no route, and `*path` does not match a part with an escaped slash.
- **Open a path value below a `Dir`**, as with `sys.fs.dir("public")?.read(&path)`. A link, or on Windows a `\` or a drive, could leave a path you build yourself.
- `http.ServerRequest.from(http.Request(..))` makes a request without a network, to test a handler. A handler that needs a store is written [where the store is](examples/web.md).

## Forms

| Function | Returns |
|---|---|
| `http.Form.read(&request, most)` | `Result(Form, FormError)` for `application/x-www-form-urlencoded` of at most `most` bytes |
| `form.get(name)`, `form.list(name)`, `form.pairs` | the first value, all values of this name, all fields in order |
| `http.Request.form(url, &pairs)` | a request that POSTs them |
| `why.status()` | the status for a `FormError`: 415 for another type, 413 for too much, 400 otherwise |

### File uploads

Forms with files, `multipart/form-data`, come piece by piece, so a file does not have to fit in memory:

```
use std.fs
use std.http

keep := (request: &http.ServerRequest, to: &fs.File) -> Result((), http.FormError) {
    mut parts := http.Parts.from(request)?
    while parts.next!()? is Some(part) {
        if part.file is None { continue }
        while {
            bytes := parts.read!(16_384)?
            if bytes.len() == 0 { break }
            to.write(&bytes).map_err(http.Unread)?
        }
    }
    Ok(())
}
```

| Function | Returns |
|---|---|
| `http.Parts.from(&request, most = 1000)` | `Result(Parts, FormError)`. More than `most` parts are an error |
| `parts.next!()` | `Result(Option(Part), FormError)` with `name`, `file` and `headers`, `None` at the end |
| `parts.read!(most)`, `parts.body!(most)` | a piece of this part, empty at its end; all that is left of it |
| `http.multipart(url, sections, &random)` | `Option(Request)` that sends each `http.Section(name, body, file, kind)`. With a `file` name it is a file |

`file` is the name without directories. **It can still name an existing file, or one the system treats specially, so make up your own name.**

## Cookies

| Function | Does |
|---|---|
| `headers.cookie(name)`, `headers.cookies()` | returns the first cookie of this name; all of them |
| `headers.set_cookie!(&cookie)` | adds one to a response. False for one a browser would not keep |
| `http.Cookie.gone(name)` | removes a cookie |

`http.Cookie(name, value, ..)` has these fields too:

| Field | Is |
|---|---|
| `age` | how long the browser keeps it, in nanoseconds, rounded up to seconds. Unset, until the browser closes |
| `path`, `domain` | where it is sent. By default `/` and only this host |
| `is_secure` | only sent over TLS, `True` by default. Browsers make an exception for `localhost` |
| `is_http_only` | hidden from scripts (`HttpOnly`), `True` by default |
| `site` | which requests from other sites carry it: `http.Strict` none, `http.Lax` links that lead here, `http.Any` all |

A value takes letters, digits and signs, but no blank, `"`, `,`, `;` or `\\`. A name starting with `__Host-` is refused unless it is for this host only. **Whoever has the browser can read and change a cookie**, so store a random number in it, not a name.

## WebSocket

Messages in both directions over one connection (RFC 6455):

```
use std.http

echo := (socket: &http.Socket) {
    while socket.read() is Ok(Some(message)) { if socket.send(&message) is Err(_) { return } }
}
answer := (request: &http.ServerRequest) -> http.Response {
    request.url.path() is {
        "/chat" => request.socket(echo)
        _ => http.Response.plain("not found", status = 404)
    }
}
```

| Function | Does |
|---|---|
| `request.socket(work, ..)` | turns the connection into a socket, runs `work` with it and closes it. Returns the handler's answer, also when nobody asked for a socket |
| `request.upgrade(..)` | turns it into a socket that the server looks after. **It holds no task while it is silent**, so thousands can be open |
| `client.socket(url, headers, ..)` | opens one to a `ws://` or `wss://` URL |

| Option | Is |
|---|---|
| `most` | how many bytes a message can have, 1,048,576 |
| `idle` | after this much silence the other side is pinged, and after as long again it is gone. 30 seconds |
| `protocols` | what this side speaks, best first |
| `origins` | server only: the pages that may use it, such as `["https://example.org"]` |

**Without `origins`, only pages of the host that the request names can connect, and on TLS only those loaded over TLS.** A browser sends cookies no matter who asks. Set `origins` on a server without a login in a private network: a page can point its own name at an address in there, and then both names match.

| On a `Socket` | Returns |
|---|---|
| `read()` | `Result(Option(Message), io.Error)`: `http.Text(str)` or `http.Binary(bytes)`, and `None` after the other side closed |
| `send(&message)` | `Result((), io.Error)`. Several tasks can send while one reads |
| `close(code = 1000, reason = "")` | closes it, as do the end of the function and dropping the value |
| `closing()` | `Option(Closing)` with the `code` and `reason` of the other side, or the code this side refused a message with |
| `protocol` | the protocol both chose |

- Each 16 KB of a started message has to arrive within twice `idle`. `read` answers pings, so a side that never reads is dropped after a while. `talk` needs no answer to them: one that waits for room is replaced by the next.
- Each open socket of `request.socket` has a task: one of the server's `workers`, or of those [`waiting`](http.md#limits) while it waits for its client.
- It works over HTTP/1.1, which browsers ask for by themselves.

The server's `talk` hears what happens on the sockets of `request.upgrade`, one thing after the other for each:

```
use std.http

answer := (socket: &Rc(http.Socket), said: http.Talk) {
    if said is http.Said(message) { _ = socket.value().send(&message) }
}
serve := (sys: &System) -> Result(()) {
    server := http.Server(&sys.tasks, &sys.clock, talk = Some(answer))
    server.run(sys.net.listen(8080)?, (request) { request.upgrade() })?
    Ok(())
}
```

- `Opened` comes first and once, `Ended` last and once, with what `closing()` says. Keep a copy of the `Rc` to send at any time, and drop it on `Ended`: until then the connection stays open.
- `send` waits while the client reads too slowly, up to `idle` for each 16 KB. In `talk` that takes one of the tasks that can be [`waiting`](http.md#limits).
- When the door gives nobody anymore, a socket that is silent for a second is closed with 1001, and one that goes on talking after the [`grace`](http.md#limits).

## Example

Tests for routes, forms and cookies, and a chat over one socket, are in [examples/web.md](examples/web.md).
