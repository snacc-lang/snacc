# A topic

What one posts to `/say`, all who listen at `/live` hear. In a browser, `new EventSource("/live")` listens.

## std.http

```
use std.crypto.x509
use std.http
use std.strings
use std.tasks
use std.time

answer := (request: &http.ServerRequest, news: &http.Topic) -> http.Response {
    request.url.path() is {
        "/live" => request.listen(news)
        "/say" => {
            said := request.body(1000).ok().or([])
            news.send(&http.Event(str.from(&said)))
            http.Response.plain("{news.len()} heard it")
        }
        _ => http.Response.plain("nothing here", status = 404)
    }
}
main := (sys: System) -> Result(()) {
    news := http.Topic.new()
    door := sys.net.listen(0)?
    base := "http://127.0.0.1:{door.port()?}"
    for done in sys.tasks.together(&[True, False], (side) -> Result(()) {
        if side {
            http.Server(&sys.tasks, &sys.clock).run(door.incoming(), (request) {
                answer(request, &news)
            })?
            return Ok(())
        }
        roots := x509.Roots.system(&sys.fs)?
        client := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
        live := client.get("{base}/live")?
        posted := http.Request(http.Post, "{base}/say", body = http.Body.Bytes("hello".bytes()))
        sys.stdout.print(str.from(&client.send(&posted)?.body(100)?))
        sys.stdout.print(str.from(&live.read(100)?).trim().copy())
        door.close()
        Ok(())
    })? { done? }
    Ok(())
}
```
```output
1 heard it
data: hello
```
