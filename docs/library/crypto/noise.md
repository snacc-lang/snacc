# std.crypto.noise

An encrypted connection between two programs that know keys and no names, such as a device and its server, or two peers. It is [Noise](https://noiseprotocol.org/noise.html) revision 34, which WireGuard and WhatsApp build on. **For the web, and wherever there are certificates, take [tls](../network/tls.md).**

```parts
use std.crypto.noise
use std.crypto.x25519

call := (sys: &System, own: x25519.PrivateKey, server: x25519.PublicKey) -> Option(noise.Handshake) {
    noise.Handshake.ik(own, server, &sys.random)
}
```

| Pattern | Who knows what | Messages | For |
|---|---|---|---|
| `NK` | the initiator knows the responder's key and has none itself | 2 | a public server |
| `XX` | neither knows anything, and each learns the other's key | 3 | peers that meet for the first time |
| `IK` | the initiator knows the responder's key, who learns the initiator's | 2 | a client with an account |

## Handshake

| Function | Gives |
|---|---|
| `Handshake.nk(their, &sys.random)`, `Handshake.ik(own, their, &sys.random)` | `Option(Handshake)` of the initiator. `None` for a key of low order, which no honest side has |
| `Handshake.xx(own, &sys.random)` | `Handshake` of the initiator |
| `Handshake.answer(pattern, own, &sys.random)` | `Handshake` of the responder |
| `write!(&payload)` | the next message, with a payload if there is one |
| `read!(&message)` | `Result(List(u8), Error)`, the payload |
| `their()` | `Option(x25519.PublicKey)`, the other side's key once known |
| `finish!()` | `Option(Session)` after the last message, only once |

- After an error, or a message out of turn, the handshake has failed, and every further `read!` is an error. `write!` out of turn or after an error panics.
- Each constructor takes `prologue`, bytes both sides have to agree on, such as a protocol version, and `cipher`: `noise.ChaCha20` by default, or `noise.Aes256`. The hash is SHA-256.

## Session

| On a `Session` | Is |
|---|---|
| `sender.seal!(&message)`, `receiver.open!(&sealed)` | messages in order, each 16 bytes longer. Both take `associated` |
| `sender.rekey!()`, `receiver.rekey!()` | a new key, at the same point on both sides. It cannot read earlier messages |
| `hash` | 32 bytes equal on both sides and unique to the session, to sign over |
| `their` | the other side's key, `None` for the responder of `NK` |

## What to watch

- **Check `their`.** `XX` and the responder of `IK` accept anybody with a key, so your program decides who may come in.
- **The first message's payload can be replayed.** Somebody can record and resend it, and whoever gets the responder's key later can read it. Put nothing in it that does something. In `XX` anybody can read and change it, which only shows when the second message does not open.
- A message has at most 65,535 bytes and does not say its own length. Over TCP send the length first, in two bytes.
- A lost or changed message does not open, and the receiver keeps waiting for it. So sessions do not work over UDP.

## Example

```test
use std.crypto.noise
use std.crypto.x25519
use std.strings
use std.testing

test "a client that the server knows" {
    // `sys.random` in a program.
    (one, two) := (testing.entropy(1), testing.entropy(2))
    client := x25519.PrivateKey.random(&one)
    server := x25519.PrivateKey.random(&two)
    known := client.public()
    version := "chat 1".bytes()

    mut first := noise.Handshake.ik(client, server.public(), &one, &version)?
    mut second := noise.Handshake.answer(noise.IK, server, &two, &version)
    second.read!(&first.write!()) == Ok([])
    second.their() == Some(known)
    first.read!(&second.write!(&"welcome".bytes())) == Ok("welcome".bytes())

    mut here := first.finish!()?
    mut there := second.finish!()?
    here.hash == there.hash
    there.receiver.open!(&here.sender.seal!(&"hello".bytes())) == Ok("hello".bytes())
    here.sender.rekey!()
    there.receiver.rekey!()
    there.receiver.open!(&here.sender.seal!(&"again".bytes())) == Ok("again".bytes())
}
test "two that meet for the first time" {
    (one, two) := (testing.entropy(3), testing.entropy(4))
    mut first := noise.Handshake.xx(x25519.PrivateKey.random(&one), &one)
    mut second := noise.Handshake.answer(noise.XX, x25519.PrivateKey.random(&two), &two)
    second.read!(&first.write!()) == Ok([])
    first.read!(&second.write!()) == Ok([])
    second.read!(&first.write!()) == Ok([])
    first.finish!()?.hash == second.finish!()?.hash
}
test "a public server" {
    (one, two) := (testing.entropy(5), testing.entropy(6))
    server := x25519.PrivateKey.random(&two)
    mut first := noise.Handshake.nk(server.public(), &one, cipher = noise.Aes256)?
    mut second := noise.Handshake.answer(noise.NK, server, &two, cipher = noise.Aes256)
    mut sent := first.write!()
    sent[40] = bits.xor(sent[40], 1)
    second.read!(&sent) == Err(noise.Unauthentic)
}
```
