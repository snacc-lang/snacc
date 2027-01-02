# std.quic

**This module is new and not settled.** It is tested against another implementation and against peers that mean harm, but it has not been in use for long. Its functions can change or move out of `std` before version 1.

QUIC version 1 (RFC 9000 to 9002): many streams in one connection over UDP. [HTTP/3](http3.md) runs on it. Use it when a lost datagram should only delay its own streams. TLS 1.3 is always on, and a handshake takes one round trip less than TLS over TCP.

```parts
use std.crypto.x509
use std.net
use std.quic

ask := (sys: &System, to: net.Addr) -> Result(str) {
    roots := x509.Roots.system(&sys.fs)?
    client := quic.Client(&roots, &sys.random, &sys.clock, ["echo"])
    socket := quic.Socket.new(sys.net.udp(address = "0.0.0.0")?)?
    link := client.connect(&socket, to, "example.org")?
    stream := link.open()?
    stream.write(&"hello".bytes())?
    stream.finish()?
    Ok(str.from(&stream.read(100)?))
}
```

## Connecting

`quic.Socket.new(sys.net.udp())` takes over a UDP socket, for any number of connections that go out and come in. A `Client` has `connect(&socket, addr, name)`, and a `Server` has `accept(&socket, arrival)` for each of `socket.arrivals()`. Accept in the client's task, since a slow client takes its time. `sys.net.resolve` gives the address of a name.

A server that restarts passes the same `keys.Key(32)` as `resets`, so that old clients hear at once that their connections are gone. No other server behind its address may have the key.

`protocols` names what you speak inside, such as `["h3"]`. Both sides need one in common, or there is no connection.

| Option | Is |
|---|---|
| `limits` | `quic.Limits(datagram, data, stream, both, one, idle)` |
| `clients` | server only: who has to have signed client certificates |
| `identities` | server only: [more certificates](tls.md#several-names), by name |
| `preferred` | server only: an address that clients are to use after the handshake |
| `timeout` | for a whole handshake, in nanoseconds. 10 seconds |

| `Limits` | Limits | Default |
|---|---|---|
| `datagram` | the longest datagram that is sent and taken, 1,200 to 65,527 | 65,527 |
| `data`, `stream` | bytes that may wait here, in all and per stream | 1 MiB, 256 KiB |
| `both`, `one` | streams the other side may have open, two-way and one-way | 100, 100 |
| `idle` | nanoseconds of silence before the connection is over | 30 seconds |

**All connections of a socket share `shared` bytes of room, 64 MiB.** Each can have 64 KiB waiting here, and up to `data` once your program reads and the socket has room left. Without room a connection goes on with its 64 KiB, which makes large uploads over long distances slower. Streams that your program leaves unread count too, and can then hold up the one it waits for, so read all of them or `stop` them. What you write waits here too until the other side has it: up to 256 KiB for a stream, and 64 KiB for a connection plus 1 MiB from the same room. After that `write` waits.

## Connections and streams

A `Connection` has `open` for a new `Stream` and `accept` for one that the other side opened. The other side hears of a stream with its first bytes. A `Stream` has `read`, `write`, `finish`, after which the other side can still write, and `flush`, which waits until all has arrived. `reset(code)` and `stop(code)` give up sending or receiving, and `close(code, reason)` ends the whole connection. `snacc doc quic` lists all of it, with what each does.

- `io.read_all`, `io.lines` and `io.copy` take `&stream.io()`. Its errors are `io.Error`: `TimedOut` for a wait, `Closed` for a stream that is over, with any code of the other side in `what`. `finish()` stays with the stream.
- A connection can be used by several tasks, and one task can read a stream while another writes. **Waits have no end by themselves**, since the other side can stay and say nothing. `open`, `accept`, `read`, `write` and `flush` take a `timeout` in nanoseconds, such as `timeout = Some(5 * time.second)`. After that the error is `Io` with `io.TimedOut`, and the stream can still be used.
- A `Stream` dropped without `finish` is reset with code 0, and the rest is not read.
- A dropped connection ends once the other side has all that was written, or takes nothing of it for `idle`, as long as some task still waits. When its socket is dropped before that, it ends at once and nothing is sent again, so call `flush()` first.

## Somebody has to wait

**The connections of a socket have no thread of their own.** A task that waits for a stream, a client or a handshake also reads for all others on that socket, answers, and resends what got lost. A `write` takes in what has already come. A server that waits for clients always does. A program with only a client that computes for long stays silent to the other side. The other side's `flush` can then wait as long, for the news that all arrived.

## When the way changes

**A connection stays when the other side's address changes.** A NAT that gives it another port, or a client that went to another network, is followed as soon as a datagram of the connection comes from there. The new address is asked whether it is the other side, and until it answers it gets at most three times what came from there. Somebody who copies datagrams and sends them from elsewhere cannot lead the connection away for longer than that question takes.

When your own machine gets another address, such as a phone that leaves the wifi, give the socket a new one:

```parts
use std.io
use std.net
use std.quic

moved := (sys: &System, socket: &quic.Socket) -> Result((), io.Error) {
    socket.rebind(sys.net.udp(address = "0.0.0.0")?)
}
```

The connections that this side began move to it. Each takes a new connection identifier first, so that somebody who sees both networks cannot tell that they are one connection by it. A connection whose server said that clients may not move stays where it was.

A server can send its clients to another address after the handshake. `listen` there with the same socket, and name it:

```parts
use std.crypto.tls
use std.io
use std.net
use std.quic
use std.random
use std.time

listens := (sys: &System, socket: &quic.Socket, port: int) -> Result((), io.Error) {
    socket.listen(sys.net.udp(port = port, address = "0.0.0.0")?)
    Ok(())
}
rather := (sys: &System, identity: &tls.Identity, there: net.Addr) {
    server := quic.Server(identity, &sys.random, &sys.clock, ["echo"], preferred = Some(there))
    _ = server
}
```

A client goes there only when the new address answers, and never from a public address to one of its own machine or net.

## How fast the way is used

- **Datagrams start at 1,200 bytes and grow** to what the way takes, found by trying (RFC 8899). When large ones stop arriving, it goes back to 1,200 and looks again. `Limits(datagram = 1200)` turns the search off.
- Marks of routers that are full (ECN) make a connection slow down before anything is lost. A way that takes the marks off or drops marked datagrams is noticed, and they are no longer set.
- How much is on the way grows and shrinks as CUBIC (RFC 9438) says, and datagrams are paced.

On macOS and Windows datagrams grow and connections move as on Linux, but there are no marks and each datagram is a call of its own.

## Errors and limits

| `Error` | When |
|---|---|
| `Io` | the network, with `io.TimedOut` after silence |
| `Protocol` | a side broke the rules |
| `Closed`, `Reset`, `Stopped` | with the codes of the program |
| `Over` | the stream is over |

- Before a client has proven its address, a server sends it at most three times what came from there. One that answers a `Retry` with a wrong or old token is told so (`INVALID_TOKEN`).
- There is no data in the first datagram (0-RTT), which others could replay.
- Of a connection three ways are remembered beside the one in use, and each side gives the other at most 4 names for it.

## Example

A server and a client in one program is in [examples/quic.md](examples/quic.md).
