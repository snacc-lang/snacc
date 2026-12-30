# std.crypto.noise
A connection between two programs that know keys and no names: a device and its server, or two peers. It is [Noise](https://noiseprotocol.org/noise.html), revision 34, which WireGuard and WhatsApp build on. **For the web, and wherever there are certificates, take [tls](tls.md).**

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
