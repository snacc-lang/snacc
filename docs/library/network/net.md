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

`sys.net.host(name, port)` is a `Host`, the right to connect to this port of this machine only, and `host.connect()` gives a `Stream`. `sys.net.resolve(name)` gives the addresses of a host name; for other records see [`std.net.dns`](dns.md).

`snacc doc net` lists all of `std.net`, with what each does.

## A part of the network

Code that talks to one service needs no more than that one.

```parts
use std.io
use std.net

main := (sys: System) -> Result(()) {
    api := sys.net.only(&["api.example.org:443", "10.0.0.0/8:5432"])?
    // Not one of them: this is `io.Outside`, and nobody looks the name up.
    refused := api.host("example.org", 443).connect() is Err(why) and why.kind == io.Outside
    sys.stdout.print("{refused}")
    Ok(())
}
```

`only` and `public` give a `Net` that reaches less than the one it came from.

A place is a host and a port: `api.example.org:443`, `10.0.0.7:5432`, `[::1]:80`, a network like `10.0.0.0/8:443`, and `*` for any port. It holds for every protocol, [UDP and QUIC](sockets.md) too, and after a redirect.

- **A name counts as it is asked for.** `api.example.org:443` lets nobody ask for its address. What the name resolves to is reached, also an address of your own network, and can be used by itself from then on. For a name that you don't trust write `sys.net.public().only(..)?`. A short name is judged as it is written, and then completed by the system's search list.
- `public` is for an address that a stranger gave. It judges what the name leads to, right before it connects. A check of your own before that comes too early, since the next lookup can give another address.
- Other names are not even looked up, since a question is a message to whoever answers it. [`dns.resolver`](dns.md) needs its servers among the places, such as `127.0.0.53:53`.
- To listen, list the address and port that `listen` gets. `public` listens nowhere. `udp()` on port 0 is always there, for who asks. A datagram goes to a place or nowhere, so a server on UDP also lists its clients, like `10.0.0.0/8:*`.
- `only` of an `only` reaches what both have.
- **A proxy reaches what it wants.** [`client.via`](site.md) needs the proxy among the places and what is asked for as well, but other code can tell the proxy anything.

## Listening

`sys.net.listen(port)` gives a `Listener`. `accept` waits for one connection, and `for stream in door` takes them all until `close`.

- Other machines only reach the listener at an address they know. Listen on `"0.0.0.0"` for all of them. On macOS another program can then still take the same port on one address, such as `127.0.0.1`, and gets the connections to it.
- An item of the loop is a `Result`, since one failed connection is no reason to stop.
- As many connections can wait for `accept` as the system allows, such as `somaxconn` on Linux. A [Unix socket](sockets.md#unix-sockets) holds 128.

## Streams

A `Stream` is an `io.Reader` and an `io.Writer`, and it closes when it is dropped.

`write` waits until all is gone, and `write_within` says how much went in a given time, as [that of a program](../system/process.md#while-it-runs) does. `shutdown` ends one direction only.

## Example

A server and a client in one program, datagrams and Unix sockets are in [examples/net.md](examples/net.md).
