# Key encapsulation

ML-KEM does what X25519 does, in one direction, and no quantum computer is known to break it. Whoever wants a secret with the holder of a key makes one with the public key, and sends the ciphertext:

| | |
|---|---|
| `mlkem.DecapsulationKey768.random(&sys.random)` | the private key. `reveal()` gives the 64 bytes to keep |
| `key.public()`, `EncapsulationKey768.from(&bytes)` | the public one. `None` when it is not one in the standard's form |
| `public.encapsulate(&sys.random)` | an `Encapsulation`: `secret`, a `Key(32)`, and `ciphertext`, which is sent |
| `key.decapsulate(&ciphertext)` | the same `secret`. `None` for another length |

- There are three sizes, `512`, `768` and `1024`, and a key of one does not fit another. Take 768 when nobody asks for another one.
- **A ciphertext that is wrong gives other bytes, and no error.** The standard wants that. The two sides notice when what they encrypt with it does not open.
- `DecapsulationKey768.from` also takes the long form of 2400 bytes that other programs keep, and looks whether its public half is one and has the hash that stands behind it.
- The `secret` can be a key as it is. It does not say who the other side is, as with X25519.

ML-KEM is young. `std.crypto.xwing` joins ML-KEM-768 and X25519, and its secret is safe as long as one of the two is: **take it when both sides are yours**. It is used in the same way, with `xwing.DecapsulationKey`, whose `reveal()` gives 32, and `xwing.EncapsulationKey`. Its public key has 1216 bytes and its ciphertext 1120. It is a draft, and a later version of it could give other bytes.

## std.crypto.mlkem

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
    key.decapsulate(&made.ciphertext)? == made.secret
    made.secret.reveal().len() == 32
}
test "kept, and a ciphertext that is wrong" {
    key := mlkem.DecapsulationKey512.from(&List.repeat(u8(1), 64))?
    key.str() == "DecapsulationKey"
    key == mlkem.DecapsulationKey512.from(key.reveal())?
    made := key.public().encapsulate(&testing.entropy(1))
    mut changed := made.ciphertext.copy()
    changed[0] = bits.xor(changed[0], 1)
    // Other bytes, and always the same ones.
    key.decapsulate(&changed)? != made.secret
    key.decapsulate(&changed) == key.decapsulate(&changed)
    key.decapsulate(&[]) == None
}
```

## std.crypto.xwing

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
