# std.http, a site and its client

Tested programs for [a site and a client that stays](../site.md). Without a network:

```test
use std.compress
use std.http
use std.io
use std.lists
use std.strings
use std.testing

asked := (url: &str, name: &str, value: &str) -> http.ServerRequest {
    given := http.Headers.from(&[(name.copy(), value.copy())]).expect("headers")
    http.ServerRequest.from(http.Request(http.Get, "https://a{url}", given)).ok().expect("a request")
}
body := (response: &http.Response) -> int {
    response.body is { http.Bytes(bytes) => bytes.len(), _ => -1 }
}

test "files" {
    files := http.Files(testing.dir([("a.txt", "0123456789"), (".env", "x")]))
    all := files.answer(&asked("/a.txt", "range", "bytes=2-4"))
    all.status == 206 and all.headers.get("content-range") == Some("bytes 2-4/10")
    files.answer(&asked("/.env", "a", "b")).status == 404
    files.path(&asked("/x/a%2F..", "a", "b").url) == None
    stat := files.dir.stat("a.txt")?
    files.send(&asked("/", "a", "b"), "a.txt", &stat)?.status == 200
    http.media_type("a.css") == "text/css; charset=utf-8" and http.is_packable("text/css")
    http.refused(&io.Error("a", io.Denied)).status == 403
}
test "answers" {
    page := http.Response.html(&"<p>".repeat(1000))
    request := asked("/", "accept-encoding", "gzip")
    small := http.packed(&request, page)
    small.headers.get("content-encoding") == Some("gzip") and body(&small) < 100
    once := http.fresh(&request, http.Response.plain("x"))
    once.headers.get("etag") == Some(http.tag_of(&"x".bytes()))
    again := asked("/", "if-none-match", &http.tag_of(&"x".bytes()))
    http.fresh(&again, http.Response.plain("x")).status == 304
    refused := http.precondition(&asked("/", "if-match", "\"old\""), tag = Some("\"new\""))
    refused is Some(it) and it.status == 412
    http.secured(&request, http.Response(204)).headers.get("x-frame-options") == Some("DENY")
}
test "who may" {
    hello := (_request: &http.ServerRequest) -> http.Response { http.Response.plain("hello") }
    login := http.Login.bearer("api", "t0ken")
    login.answer(&asked("/", "authorization", "Bearer t0ken"), hello).status == 200
    login.answer(&asked("/", "a", "b"), hello).status == 401
    basic := http.Login.basic("site", "ann:sesame")
    not basic.lets_in(&asked("/", "a", "b").headers) and basic.refusal().status == 401
    rules := http.Cors(["https://b"])
    said := rules.answer(&asked("/", "origin", "https://b"), hello)
    said.headers.get("access-control-allow-origin") == Some("https://b")
}
test "an event" {
    http.Event("done", name = "job").str() == "event: job\ndata: done\n\n"
}
test "the parts of a stream" {
    mut to := compress.Encoder.new(compress.Zstd)
    mut all := to.push!(&"one ".bytes())
    all.extend!(&to.push!(&"two".bytes()))
    all.extend!(&to.finish!())
    compress.unpack(&all, compress.Zstd) == Ok("one two".bytes())
}
```

A server with a log and a rate, and a client that keeps cookies, asks again and saves:

```
use std.crypto.x509
use std.fs
use std.http
use std.io
use std.log
use std.strings
use std.tasks
use std.time

Ticks := (left: tasks.Shared(int)) {
    pub next := (&self) -> Option(http.Event) {
        left := self.left.change((it) { it -= 1, it.copy() })
        left < 0 => None
        Some(http.Event("{left}"))
    }
}
ask := (sys: &System, port: int, dir: &fs.Dir) -> Result(()) {
    roots := x509.Roots.system(&sys.fs)?
    jar := http.Jar.new()
    plain := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
    // Each is like the one before, which it borrows from.
    timed := plain.timed(http.Timeouts(connect = 5 * time.second))
    client := timed.keeping(&jar)
    base := "http://127.0.0.1:{port}"
    ticks := client.send(&http.Request(http.Get, "{base}/ticks"), retry = Some(http.Retry(attempts = 2)))?
    sys.stdout.print(str.from(&ticks.body(100)?).replace("\n", " ").trim())
    saved := client.get("{base}/a.txt")?.download(dir, "copy")?
    into := dir.open("again", fs.Write)?
    copied := client.get("{base}/a.txt")?.copy(&into)?
    sys.stdout.print("{saved} {copied} {jar.len()}")
    proxied := client.via("http://127.0.0.1:{port}")?
    sys.stdout.print("{proxied.get("http://elsewhere.invalid/a.txt")?.status}")
    Ok(())
}
main := (sys: System) -> Result(()) {
    temp := sys.fs.temp_dir(".")?
    dir := temp.dir()
    fs.write_str(dir, "a.txt", "hello")?
    files := http.Files(dir.dir(".")?)
    // Only warnings, so that what is printed is the same each time.
    logger := log.new(&sys.stderr, &sys.clock, level = log.Warn)
    rate := http.Rate.new(&sys.clock, 1000)
    door := sys.net.listen(0)?
    port := door.port()?
    for done in sys.tasks.over(&[True, False], 2, (side) -> Result(()) {
        if side {
            server := http.Server(&sys.tasks, &sys.clock, served = Some((one: &http.Served) {
                http.log(&logger, one)
            }))
            server.run(door.incoming(), (request) {
                rate.answer(request, (it) {
                    it.url.path() == "/ticks" => http.events(Ticks(sys.tasks.shared(2)))
                    files.answer(it)
                })
            })?
        } else {
            asked := ask(&sys, port, dir)
            door.close()
            asked?
        }
        Ok(())
    }) { done? }
    Ok(())
}
```
```output
data: 1  data: 0
5 5 0
200
```
