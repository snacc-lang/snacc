# std.crypto.ecdh

```test
use std.crypto.ecdh
use std.testing

test "the same secret on both sides" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    one := ecdh.PrivateKey256.random(&source)
    two := ecdh.PrivateKey256.random(&source)
    // Each side has the bytes of the other's public key.
    other := ecdh.PublicKey256.from(&two.public().bytes())?
    one.shared(&other) == two.shared(&one.public())
    // The short form is the same key.
    ecdh.PublicKey256.from(&other.short())?.bytes() == other.bytes()
    ecdh.PrivateKey256.from(one.bytes())? == one and one.str() == "PrivateKey"
    ecdh.PublicKey256.from(&[4, 1, 1]) is None
}
```
