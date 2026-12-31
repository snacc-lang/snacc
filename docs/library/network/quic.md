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

| Function | Returns |
|---|---|
| `Socket.new(udp, shared = .., resets = None)` | `Result(Socket, io.Error)` over a `sys.net.udp` socket, for any number of outgoing and incoming connections. A server that restarts passes the same `keys.Key(32)` as `resets`, so that old clients hear at once that their connections are gone. No other server behind its address may have the key |
| `Client(&roots, &random, &clock, protocols, ..)` | a client that connects to servers `roots` vouch for |
| `client.connect(&socket, addr, name)` | a `Connection` after the handshake. The certificate has to be for `name`. `sys.net.resolve` gives the address |
| `Server(&identity, &random, &clock, protocols, ..)` | a server that shows this certificate, see [`tls`](tls.md) |
| `socket.arrivals()` | the incoming clients, for `sys.tasks.from`. `next!` waits for one |
| `server.accept(&socket, arrival)` | a `Connection` after the handshake. Do it in the client's task, since a slow client takes its time |

`protocols` names what you speak inside, such as `["h3"]`. Both sides need one in common, or there is no connection.

| Option | Is |
|---|---|
| `limits` | `quic.Limits(data, stream, both, one, idle)` |
| `clients` | server only: who has to have signed client certificates |
| `timeout` | for a whole handshake, in nanoseconds. 10 seconds |

| `Limits` | Limits | Default |
|---|---|---|
| `data`, `stream` | bytes that may wait here, in all and per stream | 1 MiB, 256 KiB |
| `both`, `one` | streams the other side may have open, two-way and one-way | 100, 100 |
| `idle` | nanoseconds of silence before the connection is over | 30 seconds |

**All connections of a socket share `shared` bytes of room, 64 MiB.** Each can have 64 KiB waiting here, and up to `data` once your program reads and the socket has room left. Without room a connection goes on with its 64 KiB, which makes large uploads over long distances slower. Streams that your program leaves unread count too, and can then hold up the one it waits for, so read all of them or `stop` them. What you write waits here too until the other side has it: up to 256 KiB for a stream, and 64 KiB for a connection plus 1 MiB from the same room. After that `write` waits.

## Connections and streams

| On a `Connection` | Does |
|---|---|
| `open(both = True, ..)` | returns a new `Stream`, two-way or only from here. Waits when the other side allows no more. The other side hears of it with the first bytes |
| `accept(..)` | returns the next `Stream` the other side opened |
| `close(code, reason)` | ends it at once with all its streams. The other side gets both as `Closed`, after what came before |
| `protocol()`, `peer_certificates()` | what both speak; the other side's certificates, its own first |
| `peer_addr()` | the other side's address |

| On a `Stream` | Does |
|---|---|
| `read(most, ..)` | returns `Result(List(u8), Error)`, empty at the end |
| `write(&bytes, ..)` | writes all of them. They may still be on their way afterwards |
| `finish()` | says nothing follows. The other side can still write. No error if it wants no more |
| `flush(..)` | waits until the other side has all that was written, and the end after `finish()` |
| `reset(code)`, `stop(code)` | gives up sending, or stops receiving. The other side gets the code as `Reset` or `Stopped` |
| `is_both()`, `number()` | whether it is two-way; its number |

- A connection can be used by several tasks, and one task can read a stream while another writes. **Waits have no end by themselves**, since the other side can stay and say nothing. `open`, `accept`, `read`, `write` and `flush` take a `timeout` in nanoseconds, such as `timeout = Some(5 * time.second)`. After that the error is `Io` with `io.TimedOut`, and the stream can still be used.
- A `Stream` dropped without `finish` is reset with code 0, and the rest is not read.
- A dropped connection ends once the other side has all that was written, or takes nothing of it for `idle`, as long as some task still waits. When its socket is dropped before that, it ends at once and nothing is sent again, so call `flush()` first.

## Somebody has to wait

**The connections of a socket have no thread of their own.** A task that waits for a stream, a client or a handshake also reads for all others on that socket, answers, and resends what got lost. A `write` takes in what has already come. A server that waits for clients always does. A program with only a client that computes for long stays silent to the other side.

## Errors and limits

| `Error` | When |
|---|---|
| `Io` | the network, with `io.TimedOut` after silence |
| `Protocol` | a side broke the rules |
| `Closed`, `Reset`, `Stopped` | with the codes of the program |
| `Over` | the stream is over |

- Before a client has proven its address, a server sends it at most three times what came from there. One that answers a `Retry` with a wrong or old token is told so (`INVALID_TOKEN`).
- There is no data in the first datagram (0-RTT), which others could replay, and a connection cannot move to another address.

## Example

A server and a client in one program, with a certificate that signed itself:

```
use std.crypto.tls
use std.crypto.x509
use std.net
use std.quic

// Made for this page. Nobody else may trust it, since everybody has the key.
chain := "-----BEGIN CERTIFICATE-----\nMIIBYDCCARKgAwIBAgIUPtfjvnJMcnQpkq0crWOMguzobwwwBQYDK2VwMBIxEDAO\nBgNVBAMMB2V4YW1wbGUwIBcNMjYxMjMwMTczNDM5WhgPMjEyNjEyMDYxNzM0Mzla\nMBIxEDAOBgNVBAMMB2V4YW1wbGUwKjAFBgMrZXADIQCNp5qJ4dRWB9KS0BKypP5s\nT76Q+9w+lVo0CSYqZvtOXqN4MHYwHQYDVR0OBBYEFGQd3bHbtJrnlg2CMtYUS9Ns\nkFtiMB8GA1UdIwQYMBaAFGQd3bHbtJrnlg2CMtYUS9NskFtiMBYGA1UdEQQPMA2C\nC2V4YW1wbGUub3JnMA4GA1UdDwEB/wQEAwIHgDAMBgNVHRMBAf8EAjAAMAUGAytl\ncANBAHOLXIhyvpWv1o7ABwdeqleVqpCi3fLXhKV8L8IY/V1gL8iXi0Zbb0QWPVGd\nOjFQAsuY0h1URhxTSohbgcCYFgk=\n-----END CERTIFICATE-----\n"
key := "-----BEGIN PRIVATE KEY-----\nMC4CAQAwBQYDK2VwBCIEIPaR1oPLh60mHthlHgtaDVrqjqdxz4j4lYOoW2sPYoIL\n-----END PRIVATE KEY-----\n"

serve := (sys: &System, socket: &quic.Socket) -> Result(str) {
    identity := tls.Identity.from(&chain, &key).expect("a certificate and its key")
    server := quic.Server(&identity, &sys.random, &sys.clock, ["echo"])
    mut arrivals := socket.arrivals()
    Some(one) := arrivals.next!() else => return Ok("")
    link := server.accept(socket, one?)?
    // Until the client closes it. One stream that fails is no reason to stop.
    while link.accept() is Ok(stream) { _ = answer(&stream) }
    Ok("")
}
answer := (stream: &quic.Stream) -> Result((), quic.Error) {
    stream.write(&stream.read(100)?)?
    stream.finish()
}
ask := (sys: &System, port: int) -> Result(str) {
    roots := x509.Roots.from(&chain).expect("a certificate")
    client := quic.Client(&roots, &sys.random, &sys.clock, ["echo"])
    socket := quic.Socket.new(sys.net.udp()?)?
    link := client.connect(&socket, net.Addr("127.0.0.1", port), "example.org")?
    mut out: List(str) = []
    for word in ["one", "two", "three"] {
        stream := link.open()?
        stream.write(&word.bytes())?
        stream.finish()?
        stream.flush()?
        out.push!(str.from(&stream.read(100)?))
    }
    // The other side hears that this one gives up, or wants no more.
    last := link.open(both = False)?
    last.write(&"four".bytes())?
    last.reset(5)?
    back := link.open()?
    back.stop(6)?
    out.push!("{last.number()} {last.is_both()} {last.write(&[1])}")
    from := link.peer_certificates()[0].names()
    link.close(0, "done")
    link.open() is { Ok(_) => out.push!("still open"), Err(why) => out.push!(why.str()) }
    Ok("{out} by {link.protocol()} from {from} at {link.peer_addr().host}")
}

main := (sys: System) -> Result(()) {
    udp := sys.net.udp()?
    port := udp.port()?
    socket := quic.Socket.new(udp)?
    sides := ["server", "client"]
    for said in sys.tasks.over(&sides, 2, (side) {
        { side == "server" => serve(&sys, &socket), ask(&sys, port) }
    }) {
        text := said?
        if text != "" { sys.stdout.print(text) }
    }
    Ok(())
}
```
```output
["one", "two", "three", "2 False Err(the stream is over)", "the connection was closed, code 0: done"] by echo from ["example.org"] at 127.0.0.1
```
