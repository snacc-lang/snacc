# std.crypto.noise

A connection between two programs that know keys and no names: a device and its server, or two peers. It is [Noise](https://noiseprotocol.org/noise.html), revision 34, which WireGuard and WhatsApp build on. **For the web, and wherever there are certificates, take [tls](../network/tls.md).**

```parts
use std.crypto.noise
use std.crypto.x25519

call := (sys: &System, own: x25519.PrivateKey, server: x25519.PublicKey) -> Option(noise.Handshake) {
    noise.Handshake.ik(own, server, &sys.random)
}
```

| Pattern | Who knows what | Messages | For |
|---|---|---|---|
| `NK` | the initiator the key of the responder, and has none itself | 2 | a public server |
| `XX` | nobody anything, and each learns the key of the other | 3 | peers that meet for the first time |
| `IK` | the initiator the key of the responder, who learns that of the initiator | 2 | a client with an account |

| Function | Gives |
|---|---|
| `Handshake.nk(their, &sys.random)`, `Handshake.ik(own, their, &sys.random)` | `Option(Handshake)` of the initiator. `None` for a key of low order, which no honest side has |
| `Handshake.xx(own, &sys.random)` | `Handshake` of the initiator |
| `Handshake.answer(pattern, own, &sys.random)` | `Handshake` of the responder |
| `write!(&payload)` | the next message, with a payload when there is one |
| `read!(&message)` | `Result(List(u8), Error)`, the payload. After an error, and for a message out of turn, the handshake has failed, and each further one is an error too |
| `their()` | `Option(x25519.PublicKey)`, the key of the other side as soon as it is known |
| `finish!()` | `Option(Session)` after the last message, and only once |

All that begin one take `prologue`, bytes that both sides have to agree on, such as the version of a protocol, and `cipher`: `noise.ChaCha20`, which it is when nothing is said, or `noise.Aes256`. The hash is SHA-256.

A `Session` has these:

| | |
|---|---|
| `sender.seal!(&message)`, `receiver.open!(&sealed)` | messages in order, each 16 bytes longer. Both take `associated` |
| `sender.rekey!()`, `receiver.rekey!()` | another key, at the same place on both sides. Who finds the new one cannot read what came before |
| `hash` | the same 32 bytes on both sides and in no other session, for a signature over it |
| `their` | the key of the other side, `None` for the responder of `NK` |

- **Look at `their`.** `XX` and the responder of `IK` take everybody who has a key, and only the program knows which ones may come in.
- **The payload of the first message can come twice.** Whoever records it can send it again, and who gets the key of the responder later can read it. Put nothing in it that does something. In `XX` everybody can read the first payload and change it: that only shows when the second message does not open.
- A message has at most 65,535 bytes, and nothing in it says how many. Over TCP send the length first, in two bytes.
- In a session a message that is lost or changed does not open, and the receiver goes on waiting for it. Over UDP this does not work.
- `write!` out of turn, and after an error, panics.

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
