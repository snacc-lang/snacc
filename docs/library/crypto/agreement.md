# Key agreement

Use `x25519` when two sides need a shared secret over a channel others can read. Each side has an `x25519.PrivateKey` and sends its `key.public()` to the other. `key.shared(&other)` is then the same `keys.Shared(32)` on both sides, and a listener cannot compute it.

- **It is not a key yet**, so no cipher takes it. Derive one with `hkdf.of(hash, shared.reveal(), &salt, &context)`, with both public keys in `context`.
- `shared` returns `None` for a public key of low order. Such a key gives zeros with every private key, so no honest side has one.
- **It does not say who the other side is.** Somebody in between can agree with both sides. A signature over the public keys rules that out.

## std.crypto.x25519

```test
use std.encoding.base64
use std.crypto.hkdf
use std.crypto.keys
use std.crypto.sha2
use std.crypto.x25519
use std.testing

test "both sides have the same key" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    (ada, bob) := (x25519.PrivateKey.random(&source), x25519.PrivateKey.random(&source))
    mut context := ada.public().bytes()
    context.extend(&bob.public().bytes())
    key := (shared: &keys.Shared(32)) -> keys.Key(32) {
        hkdf.of(sha2.Sha256.new, shared.reveal(), &[], &context)
    }
    key(&ada.shared(&bob.public())?) == key(&bob.shared(&ada.public())?)
}
test "kept and sent" {
    key := x25519.PrivateKey.from(&List.repeat(u8(1), 32))?
    key.str() == "PrivateKey"
    x25519.PrivateKey.from(key.reveal())?.public().bytes() == key.public().bytes()
    // Made by `openssl genpkey -algorithm x25519`, and its public key.
    private := base64.parse("MC4CAQAwBQYDK2VuBCIEINglzFrANEmfq/JJadSQAQKI0kc6VKUTxIzuz8sdFdZi")?
    public := base64.parse("MCowBQYDK2VuAyEA/4hrrY2XWQj4vllk3M/lINar1oF7NmbNKuwWKtRl5ho=")?
    own := x25519.PrivateKey.from_der(&private)?
    x25519.PublicKey.from_der(&public)?.bytes() == own.public().bytes()
    x25519.PrivateKey.from_pem(&str.from(key.pem().reveal()))? == key
    x25519.PublicKey.from_pem(&key.public().pem())? == key.public()
    // A key of low order.
    key.shared(&x25519.PublicKey.from(&List.repeat(u8(0), 32))?) == None
}
```
