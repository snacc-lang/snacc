# Datagrams and Unix sockets

`std.net` also has UDP and Unix sockets, next to [TCP](net.md). Their waits have the same timeouts and end with their [task](../concurrency/tasks.md) in the same way.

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

## UDP

| Function | Returns |
|---|---|
| `sys.net.udp(port = 0, address = "127.0.0.1")` | `Result(Udp, io.Error)`, datagrams from anybody, and to all that the `Net` [reaches](net.md#a-part-of-the-network). Port 0 picks any free one |
| `udp.receive(most = 65_535)` | `Result(Datagram, io.Error)` with `bytes` and `from`, a `net.Addr` |
| `udp.send(&bytes, &to)` | `Result((), io.Error)` |
| `udp.port()` | `Result(int, io.Error)` |
| `host.datagrams(timeout = 30 * time.second)` | `Result(Datagrams, io.Error)`, with one port of one machine only |
| `datagrams.receive(most = 65_535)`, `datagrams.send(&bytes)` | `Result(List(u8), io.Error)`; `Result((), io.Error)` |
| `set_timeout(read = .., write = ..)` | sets the timeouts of either, as for a stream |

- With the default address only this machine reaches it, and it reaches only this machine. `"0.0.0.0"` is for every machine with an IPv4 address, and `"::"` for all.
- The `to` of `send` needs an address, not a name. `sys.net.resolve` gives addresses. A target it cannot reach is `io.Unreachable`, as another machine is from `127.0.0.1`.
- That `host.datagrams` worked does not mean anybody is there. `io.Refused` from `receive` or `send` says nobody was there for an earlier one, and this one was not sent then.
- `udp` starts with no timeouts, and `datagrams` with that of its host.
- An `Addr` does not say which network interface it goes through, so an `fe80:` address can only be reached where there is one network.

A datagram arrives whole or not at all. It can also arrive twice or out of order, and it can be empty. **One with more than `most` bytes is `io.TooLong` and is lost.** One too long to send is too: more than 65,507 bytes never fit, and more than about 1,200 may not get through the internet.

Anybody can send a datagram and fake the sender address. So a server should not answer with much more than it got before it knows that the address is real.

## Unix sockets

A Unix socket is a file through which programs on one machine talk. So it belongs to a directory and not to `sys.net`: `dir.socket("app.sock")?` of a [`fs.Dir`](../system/fs.md) is the right to one name there, a `net.Unix`.

| Function | Returns |
|---|---|
| `unix.listen()` | `Result(Listener, io.Error)`, and creates the file |
| `unix.connect(timeout = 30 * time.second)` | `Result(Stream, io.Error)`, the same stream as TCP, so HTTP and TLS work over it |
| `unix.bind()` | `Result(Inbox, io.Error)`, and creates the file. It takes datagrams |
| `unix.datagrams(timeout = 30 * time.second)` | `Result(Datagrams, io.Error)`, which sends to an inbox |
| `inbox.receive(most = 65_535)`, `inbox.set_timeout(Some(nanoseconds))` | `Result(List(u8), io.Error)`; `Result((), io.Error)` |

- The file is removed with its `Listener` or `Inbox`. If a program was killed the file stays, and the next `listen` is `io.Busy`. Once you know nobody listens, remove it with `dir.remove("app.sock")`.
- **It doesn't leave its directory**, even when somebody renames that or puts a link in its place. The socket must not be a link itself, which is `io.BadPath`. `sys.fs.socket("/run/app.sock")?` has no such border and follows links.
- On Linux this needs `/proc`, and is `io.Unsupported` without it. macOS and Windows can't connect to an open file. They look before and after whether the name was changed, and it is `io.Busy` if so.
- The name has at most 80 bytes, or 103 on macOS. On Windows, and from `sys.fs`, all of the path has to fit into 107 bytes, or 103 on macOS. Longer ones are `io.TooLong`.
- Whoever can write to the file can connect. To keep others out, on every system, put it in a directory only its owner may enter.
- 128 clients can wait for a listener. More wait on Linux until there is room, and are `io.Refused` elsewhere.
- `port()`, `peer_addr()` and `own_addr()` are `io.BadAddress`, since there is none.
- A datagram of up to 60,000 bytes fits on Linux and macOS.
- Datagrams are not lost here. A sender faster than the receiver waits, up to `timeout`. There is no reply to one; use streams for that.
- Windows only has streams: `bind` and `datagrams` are `io.Unsupported`.

## Example

Programs for both are in [examples/net.md](examples/net.md).
