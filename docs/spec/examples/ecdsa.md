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
    ecdsa.PrivateKey256.from(key.reveal())? == key and key.str() == "PrivateKey"
}
test "a key from a file" {
    // `pem.parse(&text)?[0].bytes` of one that begins with `BEGIN EC PRIVATE KEY`.
    mut file: List(u8) = [0x30, 49, 2, 1, 1, 4, 32]
    file.extend!(&List.repeat(u8(1), 32))
    file.extend!(&[0xA0, 10, 6, 8, 0x2A, 0x86, 0x48, 0xCE, 0x3D, 3, 1, 7])
    ecdsa.PrivateKey256.from_der(&file)?.reveal() == &List.repeat(u8(1), 32)
    // It says which curve it is for.
    ecdsa.PrivateKey384.from_der(&file) is None
}
```
