# std.crypto.hpke

A message for the holder of a key, of whom one knows only the public half: a backup that this machine cannot read again, or a file for somebody else. It is HPKE, RFC 9180, which joins what [crypto](README.md) has: agreement on a secret, `hkdf`, and a cipher.

```parts
use std.crypto.hpke
use std.crypto.xwing

keep := (sys: &System, key: &xwing.EncapsulationKey, file: &List(u8)) -> Option(List(u8)) {
    hpke.seal(key, file, &"backup".bytes(), &sys.random)
}
```

| Function | Gives |
|---|---|
| `hpke.seal(&public, &message, &context, &sys.random)` | `Option(List(u8))`, the message with what the other side needs in front. `None` for an X25519 key of low order, which no honest side has |
| `hpke.open(&key, &sealed, &context)` | `Result(List(u8), Error)`, with the errors of the other ciphers |
| `hpke.Sender.new(&public, &context, &sys.random)` | `Option(Sender)`, for many messages. `sent()` goes to the other side first, then what `seal!(&message)` gives |
| `hpke.Receiver.new(&key, &sent, &context)` | `Option(Receiver)`, whose `open!(&sealed)` takes them in the same order |
| `export(&context)` of both | a `Key(n)` that both have, for something else such as an answer |

- **Keys** are those of `xwing` and `x25519`. Take `xwing` when both sides are yours. X25519 adds 48 bytes to a message and `xwing` 1136.
- `context` says what the message is for, and has to be the same on both sides. It is not sent and is no secret.
- All of them take a `cipher`: `hpke.ChaCha20`, which it is when nothing is said, `hpke.Aes128` or `hpke.Aes256`. The other side has to know which. `seal` and `open` also take `associated`, as in the other ciphers.
- A message that is lost or comes twice does not open, and neither do those after a lost one. The `Receiver` then still waits for the one that is due.
- **It does not say who sent it.** Everybody has the public key. Sign the message when that matters.
- **`xwing` does not refuse such a key.** Its draft has no check for it. The secret then rests on ML-KEM alone, and only for whoever made that key.
- `export` gives 8160 bytes at most and panics above, as `hkdf` does.
- Who gets hold of the private key later reads all old messages.

## Example

```test
use std.crypto.hpke
use std.crypto.keys
use std.crypto.x25519
use std.crypto.xwing
use std.strings
use std.testing

test "one message" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := xwing.DecapsulationKey.random(&source)
    context := "backup of 2026".bytes()
    sealed := hpke.seal(&key.public(), &"hello".bytes(), &context, &source)?
    hpke.open(&key, &sealed, &context) == Ok("hello".bytes())
    hpke.open(&key, &sealed, &"another use".bytes()) == Err(hpke.Unauthentic)
}
test "many messages" {
    source := testing.entropy(2)
    key := x25519.PrivateKey.random(&source)
    context := "chat".bytes()
    mut sender := hpke.Sender.new(&key.public(), &context, &source, hpke.Aes128)?
    mut receiver := hpke.Receiver.new(&key, &sender.sent(), &context, hpke.Aes128)?
    (one, two) := (sender.seal!(&"1".bytes()), sender.seal!(&"2".bytes()))
    receiver.open!(&two) == Err(hpke.Unauthentic)
    receiver.open!(&one) == Ok("1".bytes())
    receiver.open!(&two) == Ok("2".bytes())
    // A key for the answer.
    mine: keys.Key(32) = sender.export(&"answer".bytes())
    mine == receiver.export(&"answer".bytes())
}
```
