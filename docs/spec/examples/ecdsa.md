# std.crypto.ecdsa

```test
use std.crypto.ecdsa
use std.strings
use std.testing

test "a signature as a certificate has it" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := ecdsa.PrivateKey256.random(&source)
    message := "hello".bytes()
    der := key.sign(&message, &source).der()
    public := ecdsa.PublicKey256.from(&key.public().bytes())?
    public.verifies(&message, &ecdsa.Signature256.from_der(&der)?)
    not public.verifies(&"other".bytes(), &ecdsa.Signature256.from_der(&der)?)
    // The short form of the key, and the plain form of a signature.
    ecdsa.PublicKey256.from(&public.short())?.bytes() == public.bytes()
    plain := key.sign_deterministic(&message).bytes()
    plain.len() == 64 and public.verifies(&message, &ecdsa.Signature256.from(&plain)?)
    ecdsa.PrivateKey256.from(key.bytes())? == key and key.str() == "PrivateKey"
}
```
