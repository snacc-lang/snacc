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
