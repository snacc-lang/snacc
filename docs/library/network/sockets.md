# Datagrams and Unix sockets

`std.net` has TCP in [system.md](../../language/system.md), and these two next to it. Waits have the same timeouts and end with their [task](../concurrency/tasks.md) in the same way.

## UDP
| Function | Gives |
|---|---|
| `sys.net.udp(port = 0, address = "127.0.0.1")` | `Result(Udp, io.Error)`, datagrams from and to anybody; port 0 is any that is free. Only this machine reaches it, and it reaches only this machine: `"0.0.0.0"` is for every machine with an IPv4 address, and `"::"` for all |
| `udp.receive(most = 65_535)` | `Result(Datagram, io.Error)`, the next one: its `bytes`, and `from`, a `net.Addr` |
| `udp.send(&bytes, &to)` | `Result((), io.Error)`; `to` is a `net.Addr` with an address and not with a name, which `sys.net.resolve` turns into addresses. What `udp` has no way to is `io.Unreachable`, as another machine is from `127.0.0.1` |
| `udp.port()` | `Result(int, io.Error)` |
| `host.datagrams(timeout = 30 * time.second)` | `Result(Datagrams, io.Error)`, with one port of one machine and nobody else. That it worked does not say that anybody is there |
| `datagrams.receive(most = 65_535)`, `datagrams.send(&bytes)` | `Result(List(u8), io.Error)`; `Result((), io.Error)`. `io.Refused` of either says that nobody was there for one that was sent before, and this one was not sent then |
| `set_timeout(read = .., write = ..)` | of both, as for a stream. `udp` begins with none, and `datagrams` with that of its host |

An `Addr` does not say through which network of this machine it goes, so one that begins with `fe80:` can be reached where there is one network.

A datagram arrives whole or not at all. It can also arrive twice, or after a later one. An empty one is one too. One with more than `most` bytes is `io.TooLong` and is lost, and so is one that is too long to send: more than 65,507 bytes never fit, and more than about 1,200 may not get through the internet.

Anybody can send a datagram, and write any address into it as that of the sender. So a server never answers with much more than it was sent, before it knows that the address is right.

```parts
use std.net

echo := (udp: &net.Udp) -> Result(()) {
    while {
        got := udp.receive()?
        // One whom no answer reaches is no reason to stop.
        _ = udp.send(&got.bytes, &got.from)
    }
}
```

## Unix sockets
A Unix socket is a file through which the programs of one machine talk. `sys.net.unix(path)` is the right to one of them. The path has at most 107 bytes, and 103 on macOS, or it is `io.TooLong`.

| Function | Gives |
|---|---|
| `unix.listen()` | `Result(Listener, io.Error)`, which makes the file |
| `unix.connect(timeout = 30 * time.second)` | `Result(Stream, io.Error)`, the same stream as of TCP, so that HTTP and TLS go through it too |
| `unix.take()` | `Result(Inbox, io.Error)`, which makes the file and takes datagrams |
| `unix.datagrams(timeout = 30 * time.second)` | `Result(Datagrams, io.Error)`, which sends to an inbox |
| `inbox.receive(most = 65_535)`, `inbox.set_timeout(Some(nanoseconds))` | `Result(List(u8), io.Error)`; `Result((), io.Error)` |

- The file goes away with its `Listener` or `Inbox`. When a program was killed its file stays, and the next `listen` is `io.Busy`: `sys.fs.remove(path)` takes it away, once it is known that nobody listens.
- Whoever may write to the file may connect. A directory that only its owner may enter keeps others out, on every system.
- 128 may wait for a listener. Who comes after them waits on Linux until there is room, and is `io.Refused` elsewhere.
- `port()` and `peer_addr()` are `io.BadAddress`, since there is none.
- A datagram of up to 60,000 bytes fits on Linux and macOS.
- Datagrams are not lost here. Who sends more than there is room for waits, as long as `timeout`. There is no answer to one, and streams are for that.
- Windows has streams alone: `take` and `datagrams` are `io.Unsupported`.
