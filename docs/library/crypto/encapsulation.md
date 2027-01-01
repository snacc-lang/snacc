# Key encapsulation

Quantum-safe key agreement in one direction: you make a secret with the public key of the other side and send them the ciphertext. No quantum computer is known to break ML-KEM. **ML-KEM is young, so take [X-Wing](#stdcryptoxwing) when both sides are yours.**

## std.crypto.mlkem

| Function | Returns |
|---|---|
| `mlkem.DecapsulationKey768.random(&sys.random)` | the private key. `reveal()` gives the 64 bytes to keep |
| `key.public()`, `EncapsulationKey768.from(&bytes)` | the public key. `None` when it is not in the standard's form |
| `public.encapsulate(&sys.random)` | an `Encapsulation`: `secret`, a `Key(32)`, and `ciphertext`, which you send |
| `key.decapsulate(&ciphertext)` | the same `secret`. `None` for another length |
| `DecapsulationKey768.from_der(&bytes)`, `EncapsulationKey768.from_der(&bytes)` | keys from files, [as for every key](keys.md#keys-in-files), with `from_pem`, `der` and `pem` |

- The sizes are `512`, `768` and `1024`, and keys of one size do not fit another. Take 768 unless somebody asks for another.
- **A wrong ciphertext gives other bytes, not an error.** The standard wants that. Both sides notice when what they encrypt does not open.
- `DecapsulationKey768.from` also takes the 2400-byte long form that other programs keep, and checks its public half and hash.
- The `secret` can be used as a key as it is. It does not say who the other side is, as with X25519.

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
test "from the DER of a file" {
    // `pem.parse(&text)?[0].bytes`. PKCS #8 with the seed alone, as OpenSSL can write it.
    mut file: List(u8) = [0x30, 84, 2, 1, 0, 0x30, 11, 6, 9, 0x60, 0x86, 0x48, 1, 0x65, 3, 4, 4, 1]
    file.extend!(&[4, 66, 0x80, 64])
    file.extend!(&List.repeat(u8(1), 64))
    key := mlkem.DecapsulationKey512.from_der(&file)?
    key == mlkem.DecapsulationKey512.from(&List.repeat(u8(1), 64))?
    mlkem.EncapsulationKey512.from_der(&file) is None
    mlkem.DecapsulationKey512.from_pem(&str.from(key.pem().reveal()))? == key
    mlkem.EncapsulationKey512.from_pem(&key.public().pem())? == key.public()
}
```

## std.crypto.xwing

X-Wing joins ML-KEM-768 and X25519, and its secret is safe as long as one of the two is. It is used in the same way, with `xwing.DecapsulationKey` and `xwing.EncapsulationKey`.

- `reveal()` of the private key gives 32 bytes, the public key has 1216 and the ciphertext 1120.
- It is a draft, and a later version could give other bytes.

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
test "a key as a file" {
    key := xwing.DecapsulationKey.random(&testing.entropy(1))
    xwing.DecapsulationKey.from_der(key.der().reveal())? == key
    xwing.DecapsulationKey.from_pem(&str.from(key.pem().reveal()))? == key
    public := key.public()
    xwing.EncapsulationKey.from_der(&public.der())? == public
    xwing.EncapsulationKey.from_pem(&public.pem())? == public
}
```
