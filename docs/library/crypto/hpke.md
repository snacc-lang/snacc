# std.crypto.hpke

Encrypt to somebody whose public key you have: a backup this machine cannot read again, or a file for somebody else. It is HPKE (RFC 9180), which combines key agreement, `hkdf` and a cipher.

```parts
use std.crypto.hpke
use std.crypto.xwing

keep := (sys: &System, key: &xwing.EncapsulationKey, file: &List(u8)) -> Option(List(u8)) {
    hpke.seal(key, file, &"backup".bytes(), &sys.random)
}
```

| Function | Returns |
|---|---|
| `hpke.seal(&public, &message, &context, &sys.random)` | `Option(List(u8))`, the message with what the receiver needs in front |
| `hpke.open(&key, &sealed, &context)` | `Result(List(u8), Error)`, with the errors of the other ciphers |
| `hpke.Sender.new(&public, &context, &sys.random)` | `Option(Sender)`, for many messages. Send `sent()` first, then each `seal!(&message)` |
| `hpke.Receiver.new(&key, &sent, &context)` | `Option(Receiver)`, whose `open!(&sealed)` takes them in the same order |
| `export(&context)` of both | a `Key(n)` both have, for something else such as an answer |

- **Keys** are those of `xwing` and `x25519`. Take `xwing` when both sides are yours. X25519 adds 48 bytes to a message, `xwing` 1136.
- `context` says what the message is for and has to be equal on both sides. It is not sent and not secret.
- The `cipher` is `hpke.ChaCha20` by default, `hpke.Aes128` or `hpke.Aes256`, and both sides have to agree. `seal` and `open` also take `associated`, as other ciphers do.
- A message that is lost or repeated does not open, nor do those after a lost one. The `Receiver` keeps waiting for the one that is due.
- `export` gives at most 8160 bytes and panics above that, like `hkdf`.

## What it does not protect

- **It does not say who sent the message.** Everybody has the public key, so sign it when that matters.
- `seal` returns `None` for an X25519 key of low order, which no honest side has. **`xwing` does not refuse such a key**, since its draft has no check. The secret then rests on ML-KEM alone, and only for whoever made that key.
- Whoever gets the private key later can read all old messages.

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
