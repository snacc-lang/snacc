# std.crypto.secp256k1

```test
use std.crypto.secp256k1
use std.strings
use std.testing

test "a signature as Bitcoin has it" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := secp256k1.PrivateKey.random(&source)
    message := "hello".bytes()
    signature := key.sign(&message, &source)
    secp256k1.PublicKey.from(&key.public().short())?.verifies(&message, &signature)
    secp256k1.Signature.from_der(&signature.der())?.bytes() == signature.bytes()
}
```
