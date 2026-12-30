# std.crypto.mlkem

```test
use std.crypto.mlkem
use std.testing

test "a secret for the holder of a key" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := mlkem.DecapsulationKey768.random(&source)
    // The other side has the bytes of the public key.
    public := mlkem.EncapsulationKey768.from(&key.public().bytes())?
    made := public.encapsulate(&source)
    key.decapsulate(&made.ciphertext) == Some(made.secret.copy())
    made.secret.len() == 32
}
test "kept, and a ciphertext that is wrong" {
    key := mlkem.DecapsulationKey512.from(&List.repeat(u8(1), 64))?
    key.str() == "DecapsulationKey"
    key == mlkem.DecapsulationKey512.from(&key.bytes())?
    made := key.public().encapsulate(&testing.entropy(1))
    var changed := made.ciphertext.copy()
    changed[0] = bits.xor(changed[0], 1)
    // Other bytes, and always the same ones.
    key.decapsulate(&changed)? != made.secret
    key.decapsulate(&changed) == key.decapsulate(&changed)
    key.decapsulate(&[]) == None
}
```
