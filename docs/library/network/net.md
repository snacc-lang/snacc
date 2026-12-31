# std.net

| Function | Gives |
|---|---|
| `sys.net.host(name, port)` | `Host`, the right to connect to this port of this machine and to nothing else |
| `host.connect(timeout = 30 * time.second)` | `Result(Stream, io.Error)`; asks for the address of the name and tries each one, old and new. All of that takes `timeout` at most, and so may the other side say nothing later |
| `sys.net.listen(port, address = "127.0.0.1")` | `Result(Listener, io.Error)`; port 0 is any that is free. Others only reach it at an address that they know, and `"0.0.0.0"` is all of them |
| `listener.close()`, `listener.incoming()` | `close` ends every wait for a connection, also in other tasks, which give `Stopped` from then on. `incoming` goes through the connections until then, and leaves the listener to its owner |
| `sys.net.resolve(name, timeout = 30 * time.second)` | `Result(List(str), io.Error)`, the addresses of a host name |
| `door.accept()`, `door.port()` | `Result(Stream, io.Error)`, the next one that connects; `Result(int, io.Error)` |
| `for stream in door` | everyone who connects, for ever or until the [task](../concurrency/tasks.md) is stopped, each a `Result(Stream, io.Error)`, since one that goes wrong is no reason to stop |
| `door.set_timeout(Some(nanoseconds))` | `Result((), io.Error)`; nobody who comes in time is `io.TimedOut`. `None` waits for ever |
| `sys.net.udp(port = 0, address = "127.0.0.1")`, `host.datagrams()`, `sys.net.unix(path)` | [UDP and Unix sockets](sockets.md) |

A `Stream` is a `io.Reader` and a `io.Writer`. `shutdown()` says that nothing more will come from here, and `peer_addr()` gives a `Result(Addr, io.Error)` with `host` and `port`. `set_timeout(read = Some(nanoseconds), write = Some(nanoseconds))` sets the timeouts, after which reading and writing are `io.TimedOut`. One that is left out is removed, and `timeouts()` gives both as they are. An accepted stream has none. It is closed when nobody has it any more. What goes through it is not encrypted, which [`std.crypto.tls`](tls.md) does.

```parts
use std.io
use std.net

ask := (host: &net.Host, what: str) -> Result(str) {
    stream := host.connect()?
    io.write_str(&stream, what)?
    stream.shutdown()?
    Ok(io.read_str(&stream)?)
}
```
