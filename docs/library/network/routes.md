# Routes

Which handler of [`std.http`](http.md) answers which path. Tested programs are in [examples/web.md](examples/web.md).

A handler is a function at the top of a file. It gets the state that all handlers share, the request, and what stood in the path:

```
use std.http

Site := (name: str)

home := (site: &Site, _: &http.ServerRequest, _: &http.Params) -> http.Response {
    http.Response.plain(&site.name)
}
user := (_: &Site, _: &http.ServerRequest, params: &http.Params) -> http.Response {
    http.Response.plain(&params.get("id").or(""))
}
routes := () -> http.Router(Site) {
    http.Router.new([http.Route(http.Get, "/", home), http.Route(http.Get, "/users/:id", user)])
}
answer := (routes: &http.Router(Site), site: &Site, request: &http.ServerRequest) -> http.Response {
    routes.answer(site, request)
}
```

| Function | Returns |
|---|---|
| `http.Router.new(routes)` | a router. It panics for a path it cannot read, or two routes that mean the same |
| `router.answer(&state, &request)` | the handler's answer. 404 without a matching path, 405 with `allow` for another method |
| `router.find(&state, &request)` | the same, with `None` instead of 404 |
| `params.get(name)` | `Option(str)`, the value in place of a name, unescaped. `None` when the route has no such name |

- `:id` matches one non-empty part between slashes. `*path` at the end matches all that is left. `/files/*path` matches `/files/` with an empty value, but not `/files`.
- **A word wins over a `:name`, and that over a `*name`, from left to right.** The order of the list does not matter.
- `/a` and `/a/` are different paths. A GET route answers HEAD too, unless the path has its own HEAD route.
- A path with `.` or `..` has no route, and `*path` does not match a part with an escaped slash.
- **Open a path value below a `Dir`**, as with `sys.fs.dir("public")?.read(&path)`. A link, or on Windows a `\` or a drive, could leave a path you build yourself.
- `http.ServerRequest.from(http.Request(..))` makes a request without a network, to test a handler.

## State and errors

`http.Router(S)` is a router whose handlers read a `&S`. The router keeps no state, so a function can return it: the state is given with each request. What changes is a [`Shared`](../concurrency/tasks.md) or a [queue](../concurrency/tasks.md) in `S`, since many requests are answered at once. Without state it is `http.Router`, and is asked with `&()`.

A handler returns an `http.Response`, or anything else that has `response: (self) -> http.Response`, which is the interface `http.Reply`. **A `Result` of two such types is one**, so a handler can use `?`, and the error type says in one place what a client gets:

```
use std.http
use std.strings

Failed := Missing | Body(http.Error) {
    response := (self) -> http.Response {
        { self } is {
            Missing => http.Response.plain("no such thing\n", status = 404)
            Body(why) => http.Response.plain("{why}\n", status = why.status())
        }
    }
}
shout := (_: &(), request: &http.ServerRequest, _: &http.Params) -> Result(http.Response, Failed) {
    text := request.body(1_000).map_err(Body)?
    text.len() == 0 => Err(Missing)
    Ok(http.Response.plain(&str.from(&text).upper()))
}
routes := () -> http.Router((), Result(http.Response, Failed)) {
    http.Router.new([http.Route(http.Post, "/shout", shout)])
}
```

All handlers of one router return the same type. A `Result(http.Response)` has no answer for its error and is refused, since an error must not go out to a stranger by chance.

## Around the handlers

What runs before or after handlers is a function that takes the request and calls them. `http.Login`, `http.Cors`, `http.Rate` and `http.secured` are such functions, and a server's `served` hears of each answer, for a [log](http.md).

What a check finds out, such as who is signed in, goes into the state of a second router. Its handlers can't be reached without it, which the types say:

```
use std.http

App := (name: str)
Member := (app: &App, name: str)

answer := (
    open: &http.Router(App)
    closed: &http.Router(Member)
    app: &App
    request: &http.ServerRequest
) -> http.Response {
    open.find(app, request) is Some(out) => out
    request.headers.cookie("name") is Some(name) => closed.answer(&Member(app, name), request)
    http.Response.plain("sign in first\n", status = 401)
}
```

A check for a few handlers only is a function that they call with `?`. Whole programs: [links](../../../examples/large/links) is an API with a store, [diary](../../../examples/large/diary) a site with sessions, [drop](../../../examples/large/drop) an upload service with limits.
