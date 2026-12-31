# Routes, forms, cookies and WebSocket
What stands on top of [`std.http`](http.md), in the same module.

## Routes
```
use std.http

answer := (request: &http.ServerRequest, router: &http.Router) -> http.Response { router.answer(request) }
routes := () -> http.Router {
    http.Router.new([
        http.Route(http.Get, "/", (_request, _params) { http.Response.plain("hello") })
        http.Route(http.Get, "/users/:id", (_request, params) { http.Response.plain(&params.get("id")) })
        http.Route(http.Get, "/files/*path", (_request, params) { http.Response.plain(&params.get("path")) })
    ])
}
```

| | |
|---|---|
| `http.Router.new(routes)` | panics when a path cannot be read, or when two routes mean the same |
| `router.answer(&request)` | what the handler answers. 404 when no route has this path, and 405 with the header `allow` when one has it with other methods |
| `router.find(&request)` | the same, and `None` in the place of 404 |
| `params.get(name)` | what stood in the place of a name, without escapes. Panics when the route has no such name |

- `:id` stands for one part between slashes that is not empty, `*path` at the end for all that are left. `/files/*path` takes `/files/` with an empty value, and not `/files`.
- **A word wins over a `:name`, and that over a `*name`, from left to right.** The order of the list does not matter.
- `/a` and `/a/` are two paths. A route with GET answers HEAD too, unless the same path has one for HEAD.
- A path with `.` or `..` in it has no route, and `*path` takes none where a part has an escaped slash. **Open the value below a `Dir`**, as with `sys.fs.dir("public")?.read(&path)`: a link, and on Windows a `\` or a drive, could lead out of a path that was put together.
- `http.ServerRequest.of(http.Request(..))` makes a request without a network, to test a handler.

## Forms
| | |
|---|---|
| `http.Form.read(&request, most)` | `Result(Form, FormError)`: the fields of `application/x-www-form-urlencoded` with at most `most` bytes |
| `form.get(name)`, `form.list(name)`, `form.pairs` | the first value, all with this name, all fields in their order |
| `http.Request.form(url, &pairs)` | a request that sends them with POST |
| `why.status()` | what to answer for a `FormError`: 415 for another type, 413 for too much, 400 else |

Forms with files, `multipart/form-data`, come piece by piece, so a file never has to fit into the memory:

```
use std.fs
use std.http

keep := (request: &http.ServerRequest, to: &fs.File) -> Result((), http.FormError) {
    mut parts := http.Parts.of(request)?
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

| | |
|---|---|
| `http.Parts.of(&request, count = 1000)` | `Result(Parts, FormError)`. More than `count` parts are an error |
| `parts.next!()` | `Result(Option(Part), FormError)`: `name`, `file` and `headers` of the next one, `None` at the end |
| `parts.read!(most)`, `parts.body!(most)` | a piece of this part, none at its end; all that is left of it |
| `http.multipart(url, sections, &random)` | `Option(Request)` that sends each `http.Section(name, body, file, kind)`. With a `file` name it is a file |

`file` is the name without directories. It can still be the name of a file that is there already, or one that the system treats in its own way, so better make up a name.

## Cookies
| | |
|---|---|
| `headers.cookie(name)`, `headers.cookies()` | the value of the first cookie with this name; all of them |
| `headers.set_cookie!(&cookie)` | adds one to a response. False for one that a browser would not keep |
| `http.Cookie.gone(name)` | takes one back |

`http.Cookie(name, value, ..)` has more fields:

| | |
|---|---|
| `age` | how long the browser keeps it, in nanoseconds, rounded up to seconds. Without it until it is closed |
| `path`, `domain` | where it is sent: `/`, and only to this host |
| `is_secure` | only over TLS, `True`. Browsers make an exception for `localhost` |
| `is_hidden` | not for scripts (`HttpOnly`), `True` |
| `site` | with which requests from other sites it comes along: `http.Strict` none, `http.Lax` links that lead here, `http.Any` all |

The value takes letters, digits and signs but no blank, `"`, `,`, `;` or `\\`. A name that begins with `__Host-` is refused unless it is for this host alone. **A cookie can be read and changed by whoever has the browser**, so it holds a random number and not a name.

## WebSocket
Messages in both directions over one connection, RFC 6455:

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

| | |
|---|---|
| `request.socket(work, ..)` | makes the connection one, lets `work` have it and closes it after that. It gives the answer of the handler, also when nobody asked for a socket |
| `client.socket(url, headers, ..)` | opens one at a `ws://` or `wss://` URL |

Both take these, and the server also `origins`:

| Can be left out | |
|---|---|
| `most` | how many bytes a message can have, 1,048,576 |
| `idle` | after so long without a word the other side is asked whether it is there, and after the same time again it is gone. 30 seconds |
| `protocols` | those that this side speaks, the best one first |
| `origins` | the pages that may use it, such as `["https://example.org"]`, and no others. **When nothing is said only those of the host that the request names can, and on TLS only when they came over TLS**, since a browser sends the cookies along whoever asks |

| On a `Socket` | |
|---|---|
| `read()` | `Result(Option(Message), io.Error)`: `http.Text(str)` or `http.Binary(bytes)`, and `None` once the other side said goodbye |
| `send(&message)` | `Result((), io.Error)`. Several tasks can send while one reads |
| `close(code = 1000, reason = "")` | says goodbye. The end of the function or of the value does it too |
| `closing()` | `Option(Closing)`: the `code` and the `reason` of the other side |
| `protocol` | the one that both sides chose |

- **Give `origins` to a server without a login in a private network.** A page can let its own name lead to an address in there, and then both names are the same.
- Each 16 KB of a message that began have to come within twice `idle`.
- Whether somebody is there is answered by `read`, so a side that never reads is gone after a while.
- Each socket takes one of the `count` connections of a server, for as long as it is open.
- It works over HTTP/1.1. Browsers ask for that by themselves.
