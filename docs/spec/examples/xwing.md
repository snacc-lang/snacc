# std.crypto.xwing

```test
use std.crypto.xwing
use std.testing

test "a secret for the holder of a key" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := xwing.DecapsulationKey.random(&source)
    key.str() == "DecapsulationKey"
    xwing.DecapsulationKey.from(key.reveal())? == key
    // The other side has the bytes of the public key.
    public := xwing.EncapsulationKey.from(&key.public().bytes())?
    made := public.encapsulate(&source)
    key.decapsulate(&made.ciphertext)? == made.secret
    key.decapsulate(&[]) == None
}
```
