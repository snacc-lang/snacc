# std.crypto.schnorr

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
