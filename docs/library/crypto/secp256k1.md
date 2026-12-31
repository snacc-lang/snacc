# std.crypto.secp256k1

ECDSA and Schnorr signatures on the curve of Bitcoin. The functions and keys are described with [the other curves](curves.md).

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

## std.crypto.schnorr

```test
use std.crypto.schnorr
use std.strings
use std.testing

test "a signature of BIP 340" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := schnorr.PrivateKey.random(&source)
    message := "hello".bytes()
    bytes := key.sign(&message, &source).bytes()
    public := schnorr.PublicKey.from(&key.public().bytes())?
    public.verifies(&message, &schnorr.Signature.from(&bytes)?)
    not public.verifies(&"other".bytes(), &schnorr.Signature.from(&bytes)?)
    public.verifies(&message, &key.sign_deterministic(&message))
    schnorr.PrivateKey.from(key.reveal())? == key and key.str() == "PrivateKey"
}
```
