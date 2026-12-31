# std.quic

QUIC version 1, RFC 9000 to 9002: many streams in one connection over UDP. TLS 1.3 is always in it, one lost datagram holds up only the streams that it was for, and a handshake takes one round trip less than TLS over TCP.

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

| | |
|---|---|
| `Socket.new(udp)` | a `Result(Socket, io.Error)` over a socket of `sys.net.udp`, for any number of connections, those it begins and those that come |
| `Client(&roots, &random, &clock, protocols, ..)` | makes connections to servers that `roots` stand behind |
| `client.connect(&socket, addr, name)` | a `Connection` after the whole handshake. The certificate has to be for `name`. `sys.net.resolve` gives the address |
| `Server(&identity, &random, &clock, protocols, ..)` | takes connections, and shows this certificate of [`tls`](tls.md) |
| `socket.arrivals()` | the clients that come, for `sys.tasks.from`. `next!` waits for one |
| `server.accept(&socket, arrival)` | a `Connection` after the whole handshake. Do this in the task of the client, since a slow one takes its time |

`protocols` is what is spoken inside, such as `["h3"]`. Both sides need one in common, or there is no connection.

| Can be left out | |
|---|---|
| `limits` | `quic.Limits(data, stream, both, one, idle)`: how many bytes may wait here in all and in each stream, how many streams the other side may have open both ways and one way, and after how many nanoseconds of silence it is over. 1 MiB, 256 KiB, 100, 100 and 30 seconds |
| `clients` | of a server: whom clients have to be signed by |
| `timeout` | for a whole handshake, in nanoseconds. 10 seconds |

| On a `Connection` | |
|---|---|
| `open(both = True)` | a new `Stream`, both ways or only from here. Waits while there are as many as the other side allows. The other side hears of it with the first bytes |
| `accept()` | the next `Stream` that the other side began |
| `close(code, reason)` | ends it at once, with all its streams. The other side gets both as `Closed` |
| `protocol()`, `peer()` | what both speak; the certificates of the other side, its own first |

| On a `Stream` | |
|---|---|
| `read(most)` | `Result(List(u8), Error)`, empty at the end |
| `write(&bytes)` | all of them. They may still be on their way after it |
| `finish()` | nothing follows. The other side can still write. No error when that side wants no more |
| `flush()` | waits until the other side has all that was written |
| `reset(code)`, `stop(code)` | gives up sending, or wants no more of what comes. The other side gets the code as `Reset` or `Stopped` |
| `is_both()`, `number()` | whether bytes go both ways; its number |

- **Somebody has to wait.** The connections of a socket have no thread of their own: the task that waits for a stream, a client or a handshake also reads for all others of that socket, answers, and sends again what got lost. A server that waits for clients always does. While a program with nothing but a client computes for long, the other side hears nothing.
- A connection that is dropped ends once the other side has all that was written, as long as somebody still waits. Before a program ends, `flush()` is for that.
- A `Stream` that is dropped without `finish` is given up with code 0, and nobody reads the rest of it.
- Several tasks can use one connection, and one can read a stream while another one writes.
- `Error` is `Io` for the network, with `io.TimedOut` after silence, `Protocol` when one side broke the rules, `Closed`, `Reset` and `Stopped` with the codes of the program, and `Over` for a stream that is.
- Before a client has shown that it is at its address, a server sends it no more than three times what came from there.
- Not here: data in the first datagram (0-RTT), which others could send again, and a connection that moves to another address.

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
    identity := tls.Identity.load(&chain, &key).expect("a certificate and its key")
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
    from := link.peer()[0].names()
    link.close(0, "done")
    link.open() is { Ok(_) => out.push!("still open"), Err(why) => out.push!(why.str()) }
    Ok("{out} by {link.protocol()} from {from}")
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
["one", "two", "three", "2 False Err(the stream is over)", "the connection was closed, code 0: done"] by echo from ["example.org"]
```
