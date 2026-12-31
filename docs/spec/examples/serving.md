# std.http: a server that ends well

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
