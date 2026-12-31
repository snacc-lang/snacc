# std.crypto.tls

TLS 1.3, RFC 9846: a stream that nobody in between can read or change, and whose other side is who it says it is.

```
use std.crypto.tls
use std.crypto.x509
use std.io

page := (sys: &System) -> Result(str) {
    roots := x509.Roots.system(&sys.fs)?
    client := tls.Client(&roots, &sys.random, &sys.clock)
    stream := client.connect(sys.net.host("example.org", 443).connect()?, "example.org")?
    stream.write(&"GET / HTTP/1.0\r\nHost: example.org\r\n\r\n".bytes())?
    Ok(io.read_str(&stream)?)
}
```

| | |
|---|---|
| `Client(&roots, &random, &clock, ..)` | makes connections to servers that `roots` stand behind |
| `client.connect(stream, name)` | a `Stream` over this one, after the whole handshake. The certificate has to be for `name`, a domain or an address |
| `client.connect(stream, name, ticket = ..)` | the same, going on from an earlier connection to that server |
| `client.connect(stream, name, ech = ..)` | the same, with the name [hidden](#hiding-the-name) |
| `Identity.load(&chain, &key)` | a certificate with those behind it, and its key, both in PEM. `None` when one cannot be read, or they do not belong together |
| `Server(&identity, &random, &clock, ..)` | takes connections, and shows this certificate |
| `server.accept(stream)` | a `Stream` over this one, after the whole handshake |

| Can be left out | |
|---|---|
| `protocols` | what is spoken inside (ALPN), such as `["h2", "http/1.1"]`. The first of the server that the client has as well is taken. When both name some and have none in common there is no connection. A side that names none is no reason to refuse, and `protocol()` says so |
| `identity` | of a client, for a server that asks who it is |
| `oldest` | of a client: `tls.V12` for servers that have [nothing newer](#servers-with-only-tls-12). `tls.V13` |
| `clients` | of a server: whom clients have to be signed by. Those without a certificate are refused then |
| `ech` | of a server: its `EchKey`s, to read hidden names |
| `timeout` | for a whole handshake, in nanoseconds. 10 seconds |

| On a `Stream` | |
|---|---|
| `read(most)`, `write(&bytes)` | as on any stream, so all of [`std.io`](../system/io.md) works with it. One task can read while another one writes |
| `shutdown()` | says that nothing more comes. **Without it the other side has to take the end for a cut.** It can still be read from |
| `set_timeout(read, write)`, `timeouts()` | of the stream below. They are after a handshake what they were before |
| `protocol()` | what both agreed on, `None` when one of them named no `protocols` |
| `peer()` | the certificates of the other side, its own first. Empty for a client that was not asked |
| `ticket()` | an `Option(Ticket)` for the next connection to this server. It comes with what is read, and is given once |
| `version()` | `tls.V13`, or `tls.V12` for a client that allows it |
| `is_resumed()` | whether it went on from a ticket |
| `is_hidden()` | whether the name was hidden |

`connect` and `accept` take any `Transport`: whatever has the `read`, `write`, `set_timeout` and `timeouts` of a `net.Stream`.

## Going on
With a `Ticket` neither side signs or sends certificates again, though both still agree on a new key. A ticket is moved into `connect` and so is used once: whoever sees one twice knows that it is the same client. **One that does not fit is no error**: a whole handshake follows.
- It holds for a day after certificates were shown, however often a connection went on since.
- It is for the same name, and for a client with the same `identity` or without one as before.
- The client looks at the certificates of back then again: for this name, at this time, with these `roots`. The server does so with those of a client.
- Only the `Server` value that made a ticket can read it. Keep one for all connections.

## Hiding the name
Everybody on the way can read which name a client asks for. With Encrypted Client Hello, RFC 9849, they only see a public name that many servers share. The client needs the key of the server for that, which DNS has as `ech` in the record HTTPS of a name. Those bytes go into `connect`.
- **When the server has other keys by now**, `connect` gives `EchRefused(bytes)` with the new ones, for one new connection. Do not try a third time. They are empty when it has none any more. Only a server with a certificate for the public name can say so, and it never learns the name.
- Bytes with no key that we can use lead to a connection with the name in the open, as the RFC has it. `is_hidden()` tells. Bytes of another form are an error, and empty ones are as good as none.
- A server makes `EchKey.new(private, "public.example")` from a key of `x25519`, and tells DNS its `config()`. `id` tells several keys apart, and `longest` is the longest name to hide: all look as long as that one. Keep old keys in the list for as long as DNS may still give them out.
- The `Identity` of the server needs a certificate for the public name too, or nobody with an old key gets in again.
- A client without a key sends something that looks the same, so that those with one do not stand out.

## Servers with only TLS 1.2
`Client(.., oldest = tls.V12)` also takes these. A server that has TLS 1.3 still speaks that, and nobody in between can talk them down to 1.2. `Server` never offers it.
- Only what [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) still recommends: a new key for each connection (ECDHE), AES-GCM or ChaCha20-Poly1305, the extended master secret of RFC 7627, and the answer of RFC 5746 about renegotiation. A server without these gives an error.
- The certificates can be read by everybody on the way, those of the client as well.
- Such a connection gives no ticket and takes none, and a name with `ech` is only asked for in TLS 1.3.
- A certificate with a key of P-521 mostly does not work there: servers show it only to clients that have a key exchange with that curve too, and we have none.
- An `identity` with a key of RSA signs with PSS only.

## Errors
| `Error` of a handshake | |
|---|---|
| `Io(error)` | the stream below failed, was silent for too long, or was cut |
| `Certificate(why)` | an [`x509.Refusal`](x509.md): the other side is not who it has to be |
| `Alert(why)` | the other side did not want to go on |
| `Protocol(why)` | it sent what it may not, and was told so |
| `EchRefused(bytes)` | the server has other keys to hide the name, see above |

After the handshake all errors are an `io.Error`. **An end that nobody announced is `io.Corrupt` and never an end**, or somebody in between could cut a message short. So is a record that was changed. **What the other side did not like is `io.Alert(why)`** on the next read: in TLS 1.3 a client without a certificate that the server asks for hears of it there. After one of these nothing more can be read.

## What is used
- **Keys**: X25519 together with ML-KEM-768, which a quantum computer does not break either. For those that do not have it, X25519, P-256 and P-384. Each connection has keys of its own, so whoever steals the key of a certificate cannot read what was said before.
- **Records**: AES-GCM first where the CPU has instructions for it, else ChaCha20-Poly1305. A server goes by its own order.
- **Signatures**: Ed25519, Ed448, ECDSA over P-256, P-384 and P-521, and RSA with PSS, with keys of `rsaEncryption` and of `rsassaPss`.
- **Nothing here turns a check off.** A test gives `Roots.from` with a certificate of its own.

Whether a certificate was revoked [is not asked](x509.md).

## What is not here
TLS 1.2 for servers, anything older, a second handshake on the same connection, data before the handshake is over (0-RTT, which somebody can send again), and compression.

## Example

A server and a client in one program, with a certificate that signed itself:

```
use std.crypto.tls
use std.crypto.x509
use std.io
use std.net
use std.time

// Made for this page. Nobody else may trust it, since everybody has the key.
chain := "-----BEGIN CERTIFICATE-----\nMIIBYDCCARKgAwIBAgIUPtfjvnJMcnQpkq0crWOMguzobwwwBQYDK2VwMBIxEDAO\nBgNVBAMMB2V4YW1wbGUwIBcNMjYxMjMwMTczNDM5WhgPMjEyNjEyMDYxNzM0Mzla\nMBIxEDAOBgNVBAMMB2V4YW1wbGUwKjAFBgMrZXADIQCNp5qJ4dRWB9KS0BKypP5s\nT76Q+9w+lVo0CSYqZvtOXqN4MHYwHQYDVR0OBBYEFGQd3bHbtJrnlg2CMtYUS9Ns\nkFtiMB8GA1UdIwQYMBaAFGQd3bHbtJrnlg2CMtYUS9NskFtiMBYGA1UdEQQPMA2C\nC2V4YW1wbGUub3JnMA4GA1UdDwEB/wQEAwIHgDAMBgNVHRMBAf8EAjAAMAUGAytl\ncANBAHOLXIhyvpWv1o7ABwdeqleVqpCi3fLXhKV8L8IY/V1gL8iXi0Zbb0QWPVGd\nOjFQAsuY0h1URhxTSohbgcCYFgk=\n-----END CERTIFICATE-----\n"
key := "-----BEGIN PRIVATE KEY-----\nMC4CAQAwBQYDK2VwBCIEIPaR1oPLh60mHthlHgtaDVrqjqdxz4j4lYOoW2sPYoIL\n-----END PRIVATE KEY-----\n"

serve := (sys: &System, listener: &net.Listener) -> Result(str) {
    identity := tls.Identity.load(&chain, &key).expect("a certificate and its key")
    server := tls.Server(&identity, &sys.random, &sys.clock, protocols = ["echo"])
    stream := server.accept(listener.accept()?)?
    stream.write(&io.read_all(&stream)?)?
    stream.shutdown()?
    Ok("")
}
ask := (sys: &System, port: int) -> Result(str) {
    roots := x509.Roots.from(&chain).expect("a certificate")
    client := tls.Client(&roots, &sys.random, &sys.clock, protocols = ["echo"])
    stream := client.connect(sys.net.host("127.0.0.1", port).connect()?, "example.org")?
    stream.set_timeout(read = Some(5 * time.second))?
    stream.write(&"hello".bytes())?
    stream.shutdown()?
    Ok("{io.read_str(&stream)?} by {stream.protocol()} from {stream.peer()[0].names()}")
}

main := (sys: System) -> Result(()) {
    listener := sys.net.listen(0)?
    port := listener.port()?
    sides := ["server", "client"]
    for said in sys.tasks.over(&sides, 2, (side) {
        { side == "server" => serve(&sys, &listener), ask(&sys, port) }
    }) {
        text := said?
        if text != "" { sys.stdout.print("{text}") }
    }
    Ok(())
}
```
```output
hello by Some("echo") from ["example.org"]
```

```test
use std.crypto.tls

test "an identity needs both" {
    tls.Identity.load("no certificate", "no key") is None
    tls.Alert.from(40).str() == "the two sides have nothing in common"
}
```
