# Key agreement

Each side has an `x25519.PrivateKey` and gives the other one its `key.public()`. `key.shared(&other)` is then the same `Key(32)` on both sides, and whoever listened cannot work them out.

- **They are no key yet.** `hkdf.of(hash, shared.reveal(), &salt, &context)` makes one, with both public keys in `context`.
- `shared` gives `None` for a public key of low order. Such a key makes zeros of every private key, so no honest side has one.
- **It does not say who the other side is.** Somebody in between can agree with both. A signature over the public keys tells that apart.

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
    context.extend!(&bob.public().bytes())
    key := (shared: &keys.Key(32)) -> keys.Key(32) {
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
    // A key of low order.
    key.shared(&x25519.PublicKey.from(&List.repeat(u8(0), 32))?) == None
}
```
