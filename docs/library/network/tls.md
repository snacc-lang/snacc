# std.crypto.tls

TLS 1.3 (RFC 9846): a stream that nobody in between can read or change, and whose other end is who it says it is. Use it to wrap a TCP or Unix stream.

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

| Function | Returns |
|---|---|
| `Client(&roots, &random, &clock, ..)` | a client that connects to servers `roots` vouch for |
| `client.connect(stream, name)` | a `Stream` over this one, after the handshake. The certificate has to be for `name`, a domain or address |
| `client.connect(stream, name, ticket = ..)` | the same, [resuming](#resumption) an earlier connection |
| `client.connect(stream, name, ech = ..)` | the same, with the name [hidden](#hiding-the-name) |
| `Identity.from(&chain, &key)` | a certificate chain and its key, both PEM. `None` when one cannot be read or they do not match |
| `Server(&identity, &random, &clock, ..)` | a server that shows this certificate |
| `server.accept(stream)` | a `Stream` over this one, after the handshake |

`connect` and `accept` take any `Transport`: anything with the `read`, `write`, `set_timeout` and `timeouts` of a `net.Stream`. The options:

| Option | Is |
|---|---|
| `protocols` | what you speak inside (ALPN), such as `["h2", "http/1.1"]` |
| `identity` | client: for a server that asks who you are |
| `oldest` | client: `tls.V12` for servers with [nothing newer](#servers-with-only-tls-12). `tls.V13` |
| `clients` | server: who has to have signed client certificates. Clients without one are refused |
| `ech` | server: its `EchKey`s, to read hidden names |
| `keys` | server: what seals its tickets. Servers with one name can share a `tls.TicketKeys.new()` |
| `timeout` | for a whole handshake, in nanoseconds. 10 seconds |

The first protocol of the server that the client also has is taken. If both name some with none in common, there is no connection. A side that names none is accepted, and `protocol()` says so.

| On a `Stream` | Does |
|---|---|
| `read(most)`, `write(&bytes)`, `ready(timeout)` | like those of a [`net.Stream`](net.md#streams), so [`std.io`](../system/io.md) works. `ready` is `False` while only a part of a record is there. One task can read while another writes |
| `shutdown()` | says nothing more comes; you can still read. **Without it the other side has to treat the end as a cut** |
| `set_timeout(read, write)`, `timeouts()` | of the stream below. A handshake leaves them as they were |
| `protocol()` | the agreed protocol, `None` when one side named none |
| `peer_certificates()` | the other side's certificates, its own first. Empty for a client that was not asked |
| `ticket()` | `Option(Ticket)` for the next connection. It arrives with data you read, and is given once |
| `version()` | `tls.V13`, or `tls.V12` if allowed |
| `is_resumed()`, `is_hidden()` | whether it resumed from a ticket; whether the name was hidden |

## Errors

| `Error` of a handshake | |
|---|---|
| `Io(error)` | the stream below failed, was silent too long, or was cut |
| `Certificate(why)` | an [`x509.Refusal`](x509.md): the other side is not who it should be |
| `Alert(why)` | the other side refused to go on |
| `Protocol(why)` | it sent something it may not, and was told so |
| `EchRefused(bytes)` | the server has other keys to hide the name, see below |

After the handshake all errors are an `io.Error`. **An unannounced end is `io.Corrupt`, never an end**, or somebody in between could cut a message short. A changed record is `io.Corrupt` too. **What the other side disliked is `io.Alert(why)`** on the next read. In TLS 1.3 a client without a requested certificate learns it there. After one of these you cannot read more.

## Resumption

With a `Ticket` neither side signs or sends certificates again, though both still agree on a new key. A ticket is moved into `connect`, so it is used once: whoever sees it twice knows it is the same client. **A ticket that does not fit is no error**: a full handshake follows.

- It lasts a day after certificates were shown, however often a connection resumed since, and only for the same name and the same `identity` or none.
- The client checks the old certificates again, for this name, time and `roots`. The server does so for a client's.
- Only a `Server` with the same `keys` can read a ticket, so keep one `Server` for all connections, or give several the same `keys`.

## Hiding the name

Everybody on the way can read which name a client asks for. With Encrypted Client Hello (RFC 9849) they only see a public name that many servers share. The client needs the server's key, which DNS has as `ech` in the HTTPS record. Pass those bytes to `connect`.

- **If the server has new keys**, `connect` returns `EchRefused(bytes)` with them, for one new connection. Do not try a third time. They are empty when it has none anymore. Only a server with a certificate for the public name can say so, and it never learns the name.
- Bytes with no usable key lead to a connection with the name visible, as the RFC says; `is_hidden()` tells. Other bytes are an error, and empty ones count as none.
- A server makes `EchKey.new(private, "public.example")` from an `x25519` key and publishes its `config()` in DNS. `id` tells keys apart. `longest` is the longest name to hide, and all look that long.
- Keep old keys in the list while DNS may still hand them out.
- The server's `Identity` needs a certificate for the public name too, or nobody with an old key gets in again.
- A client without a key sends something that looks the same, so those with one do not stand out.

## Servers with only TLS 1.2

`Client(.., oldest = tls.V12)` also accepts these. A server with TLS 1.3 still uses it, and nobody in between can downgrade it. `Server` never offers 1.2.

- Only what [RFC 9325](https://www.rfc-editor.org/rfc/rfc9325) still recommends: a new key per connection (ECDHE), AES-GCM or ChaCha20-Poly1305, the extended master secret (RFC 7627) and renegotiation info (RFC 5746). Other servers give an error.
- Everybody on the way can read the certificates, the client's too.
- There are no tickets, and `ech` only works with TLS 1.3. An RSA `identity` signs with PSS only.
- A P-521 certificate mostly does not work: servers show it only to clients with a key exchange on that curve, and std has none.

## What is used

- **Keys**: X25519 with ML-KEM-768, which a quantum computer does not break either; otherwise X25519, P-256 or P-384. Each connection has its own keys, so a stolen certificate key does not reveal old traffic.
- **Records**: AES-GCM first if the CPU has instructions for it, else ChaCha20-Poly1305. A server uses its own order.
- **Signatures**: Ed25519, Ed448, ECDSA over P-256, P-384 and P-521, and RSA with PSS, with `rsaEncryption` or `rsassaPss` keys.
- **Nothing turns a check off.** A test uses `Roots.from` with its own certificate.

Not supported: [certificate revocation](x509.md), TLS 1.2 for servers, anything older, a second handshake on one connection, 0-RTT data (which can be replayed), and compression.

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
    identity := tls.Identity.from(&chain, &key).expect("a certificate and its key")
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
    Ok("{stream.ready(5 * time.second)?} {io.read_str(&stream)?} by {stream.protocol()} from {stream.peer_certificates()[0].names()}")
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
True hello by Some("echo") from ["example.org"]
```

```test
use std.crypto.tls

test "an identity needs both" {
    tls.Identity.from("no certificate", "no key") is None
    tls.Alert.from(40).str() == "the two sides have nothing in common"
}
```
