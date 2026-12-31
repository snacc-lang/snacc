# HTTP/3

**This is new.** It is tested against another implementation and against peers that mean harm, but it has not been in use for long.

[`std.http`](http.md) over [QUIC](quic.md) (RFC 9114). A lost datagram delays only its own request, and a new connection takes one round trip less than TLS over TCP. Your handler and your requests stay the same.

```
use std.crypto.tls
use std.http
use std.quic

serve := (sys: &System, identity: &tls.Identity) -> Result(()) {
    socket := quic.Socket.new(sys.net.udp(443, "0.0.0.0")?)?
    secure := quic.Server(identity, &sys.random, &sys.clock, ["h3"])
    server := http.Server(&sys.tasks, &sys.clock)
    server.run_quic(socket.arrivals(), &socket, &secure, (_request) { http.Response.plain("hello") })?
    Ok(())
}
```

## The server

`server.run_quic(door, &socket, &secure, handler)` answers who comes through the door, which gives the arrivals of `socket`. It ends as `run` does. The protocol of `secure` has to be `h3`.

Browsers come over TCP first. Run a server with `run_tls` beside it, and have its answers say where HTTP/3 is: `alt-svc: h3=":443"; ma=86400`.

The [limits](http.md#limits) of `http.Server` hold here as well, with these differences:

- `connections` is 10,000 by default, since all of them share one socket. A silent one holds no task and has about 20 KB of its own. The whole server, with what the handshakes left behind, grew by 75 KB for each of 500 and by 15 KB for each of 6,000.
- `streams` does not count. How many requests a client can have open is `both` in the [limits](quic.md#connecting) of `quic.Server`, 100.
- A connection has up to `parallel` requests worked on at once, so `workers` x `parallel` of them at once. Those that wait for their client count for `waiting` instead.
- A client that takes an answer slowly is not silent. It is let go when less than 16 KiB arrive within `body` or `idle`, whichever is longer.
- Once 64 clients, or a quarter of `connections`, are in the middle of their handshake, new ones first have to show that they are at their address (`Retry`). It costs them one round trip.
- `unfinished` also counts heads that are incomplete. When all together go over it, a connection with more than its part is closed.
- When all places are taken, a new client replaces the one silent the longest, or is turned away if all were busy within the last second.

## The client

`client.quic(&socket, always = False)` returns a client that asks over HTTP/3 through this socket:

```
use std.crypto.x509
use std.http
use std.quic

page := (sys: &System) -> Result(str) {
    roots := x509.Roots.system(&sys.fs)?
    socket := quic.Socket.new(sys.net.udp(address = "0.0.0.0")?)?
    plain := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
    client := plain.quic(&socket)
    answer := client.get("https://example.org/")?
    Ok(str.from(&answer.body(1_000_000)?))
}
```

- It asks over TCP until a server says `alt-svc`, and then over HTTP/3 for as long as that holds. If no connection comes about, it goes back to TCP.
- With `always` it asks every `https` server over HTTP/3, and fails where there is none.
- When a server hangs up and says that it did not look at a request, the client sends it again, also a `POST`. A body that comes from a stream cannot be sent twice.
- An `alt-svc` that names another host is ignored.
- Requests to `http` URLs and through a [proxy](site.md#a-client-that-stays) go over TCP.
- A socket at `0.0.0.0` reaches IPv4 addresses only, one at `::` reaches both.

## Not supported
Server push, which browsers dropped, requests in the first datagram (0-RTT), a compression table for headers, and WebSocket over HTTP/3.

A tested server and client in one program are in [examples/http3.md](examples/http3.md).
