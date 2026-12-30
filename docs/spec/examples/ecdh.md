# std.crypto.ecdh

```test
use std.encoding.base64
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
    ecdh.PrivateKey256.from(one.reveal())? == one and one.str() == "PrivateKey"
    ecdh.PublicKey256.from(&[4, 1, 1]) is None
}
test "keys in files" {
    // Made by `openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256`, and its public key.
    private := base64.parse("MIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIBAQQgVj0hMHGGPUpMIqOJZQPPYlk9vXMjePqQTbUNk6wyFcWhRANCAARKLJjU/98BD7VzqeEXeBno4HSWjQzXpliaU1pScAKC2ZXS0fijjAsGi60Ox9N2DWxx/wKlJfMq3/OBLdt2hcNJ")?
    public := base64.parse("MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAESiyY1P/fAQ+1c6nhF3gZ6OB0lo0M16ZYmlNaUnACgtmV0tH4o4wLBoutDsfTdg1scf8CpSXzKt/zgS3bdoXDSQ==")?
    own := ecdh.PrivateKey256.from_der(&private)?
    ecdh.PublicKey256.from_der(&public)?.bytes() == own.public().bytes()
}
```
