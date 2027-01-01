# std.net

TCP connections: connect to a server, or listen for clients. For UDP and Unix sockets see [sockets](sockets.md), and for encryption [`std.crypto.tls`](tls.md). **What goes through a plain stream is not encrypted.**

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

## Connecting

| Function | Returns |
|---|---|
| `sys.net.host(name, port)` | a `Host`, the right to connect to this port of this machine only |
| `host.connect(timeout = 30 * time.second)` | `Result(Stream, io.Error)` |
| `sys.net.resolve(name, timeout = 30 * time.second)` | `Result(List(str), io.Error)`, the addresses of a host name. For other records see [`std.net.dns`](dns.md) |

`connect` looks up the addresses of the name and tries one after the other, IPv4 and IPv6 in turn. One that is silent for 250 ms is not given up, but the next one is tried beside it, and the first that answers wins ([RFC 8305](https://www.rfc-editor.org/rfc/rfc8305)). All of that takes `timeout` at most, and the other side may stay silent that long later too. When no address works, the error is that of the first one.

## Listening

| Function | Returns |
|---|---|
| `sys.net.listen(port, address = "127.0.0.1")` | `Result(Listener, io.Error)`. Port 0 picks any free one |
| `door.accept()` | `Result(Stream, io.Error)`, the next connection |
| `door.port()` | `Result(int, io.Error)` |
| `for stream in door` | every connection, each a `Result(Stream, io.Error)` |
| `door.incoming()` | the same, without taking the listener from its owner |
| `door.set_timeout(Some(nanoseconds))` | `Result((), io.Error)`. `None` waits forever |
| `door.close()` | ends every wait for a connection, also in other tasks |

- Other machines only reach the listener at an address they know. Listen on `"0.0.0.0"` for all of them. On macOS another program can then still take the same port on one address, such as `127.0.0.1`, and gets the connections to it.
- The loop runs forever, or until its [task](../concurrency/tasks.md) is stopped. An item is a `Result`, since one failed connection is no reason to stop.
- When nobody connects within the timeout, `accept` is `io.TimedOut`.
- After `close`, waits return `Stopped`.
- As many connections can wait for `accept` as the system allows, such as `somaxconn` on Linux. A [Unix socket](sockets.md#unix-sockets) holds 128.

## Streams

A `Stream` is an `io.Reader` and an `io.Writer`, and it closes when it is dropped.

| On a `Stream` | Does |
|---|---|
| `shutdown()` | says that nothing more will be sent from here |
| `peer_addr()`, `own_addr()` | return a `Result(Addr, io.Error)` with `host` and `port`, of the other end and of this one |
| `set_timeout(read = Some(nanoseconds), write = Some(nanoseconds))` | sets the timeouts, after which reading and writing are `io.TimedOut`. A side you leave out gets none |
| `timeouts()` | returns both timeouts |
| `ready(timeout)` | returns a `Result(bool, io.Error)`, whether reading would not wait, now or within so many nanoseconds |
| `write_within(bytes, timeout)` | returns a `Result(int, io.Error)`, how many of them went within so many nanoseconds |

An accepted stream has no timeouts. After a `write` that was `io.TimedOut` nobody knows how much went: `write_within` says it, and [that of a program](../system/process.md#while-it-runs) works the same.

## Example

A server and a client in one program, datagrams and Unix sockets are in [examples/net.md](examples/net.md).
