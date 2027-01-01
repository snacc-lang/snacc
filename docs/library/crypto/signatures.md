# Signatures

Sign a message with a private key, and check it with the public key. **Take `ed25519` unless you need something else**: ML-DSA resists quantum computers, and SLH-DSA is for signatures that have to hold for decades.

## std.crypto.ed25519

`key.sign(&message)` with an `ed25519.PrivateKey` returns a `Signature`. `public.verifies(&message, &signature)` says whether that key signed exactly this message. One message always gives the same signature, and nothing random is needed.

`PrivateKey.from(&bytes)` takes the 32 bytes that RFC 8032 calls the private key. Some programs keep 64: these and the public key after them.

Libraries differ on what counts as a valid signature, so here are the rules, which are those of libsodium:

- S has to be below the order of the base point, or one signature would have several forms.
- A public key has to be a point in its only encoding. `PublicKey.from` returns `None` for others, and for a key of low order, which would fit nearly every message.
- `S B - k A` has to give the bytes of R, without the factor of 8 that RFC 8032 also allows. An R of low order is refused.

Signatures made with an honest key are valid under the rules of every library.

```test
use std.crypto.ed25519
use std.testing

test "signed and checked" {
    // `sys.random` in a program.
    key := ed25519.PrivateKey.random(&testing.entropy(1))
    signature := key.sign(&"pay 5".bytes())
    key.public().verifies(&"pay 5".bytes(), &signature)
    not key.public().verifies(&"pay 6".bytes(), &signature)
}
test "kept and sent" {
    key := ed25519.PrivateKey.from(&List.repeat(u8(1), 32))?
    key.str() == "PrivateKey"
    ed25519.PrivateKey.from(key.reveal())?.public().bytes() == key.public().bytes()
    // From a file: `pem.parse(&text)?[0].bytes`.
    mut file: List(u8) = [0x30, 46, 2, 1, 0, 0x30, 5, 6, 3, 0x2B, 0x65, 112, 4, 34, 4, 32]
    file.extend!(key.reveal())
    ed25519.PrivateKey.from_der(&file)? == key
    ed25519.PrivateKey.from_pem(&str.from(key.pem().reveal()))? == key
    ed25519.PublicKey.from_pem(&key.public().pem())? == key.public()
    public := ed25519.PublicKey.from(&key.public().bytes())?
    signature := ed25519.Signature.from(&key.sign(&[]).bytes())?
    public.verifies(&[], &signature)
    ed25519.PublicKey.from(&List.repeat(u8(0), 32)) is None
}
```

## std.crypto.mldsa

ML-DSA signatures resist quantum computers. You use it like Ed25519, with larger keys and signatures:

| Types | Public key | Signature |
|---|---|---|
| `mldsa.PrivateKey44`, `PublicKey44`, `Signature44` | 1312 bytes | 2420 bytes |
| `mldsa.PrivateKey65`, `PublicKey65`, `Signature65` | 1952 | 3309 |
| `mldsa.PrivateKey87`, `PublicKey87`, `Signature87` | 2592 | 4627 |

- `key.sign(&message, &sys.random)` gives another signature each time. `key.sign_deterministic(&message)` needs nothing random. **Prefer `sign`**: a hardware fault while signing can leak the key with `sign_deterministic`.
- Both, and `verifies`, take a `context` of at most 255 bytes as the last argument. A signature for one context is not valid for another, so one key can serve several uses. A longer context panics when signing, and `verifies` returns false.
- `reveal()` of a private key gives the 32 bytes to keep. `from` also takes the long form that other programs keep, and checks that it is consistent.
- Signing time differs between messages, since most attempts are thrown away. The standard has it that way: the number of attempts is as likely for every key. With `sign_deterministic` one message always takes as long.

```test
use std.crypto.mldsa
use std.testing

test "signed and checked" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := mldsa.PrivateKey65.random(&source)
    message := "pay 5".bytes()
    signature := key.sign(&message, &source)
    key.public().verifies(&message, &signature)
    not key.public().verifies(&"pay 6".bytes(), &signature)
    // Only for this use of the key.
    purpose := "invoices".bytes()
    other := key.sign_deterministic(&message, context = &purpose)
    key.public().verifies(&message, &other, context = &purpose)
    not key.public().verifies(&message, &other)
}
test "kept and sent" {
    key := mldsa.PrivateKey44.from(&List.repeat(u8(1), 32))?
    key.str() == "PrivateKey"
    key == mldsa.PrivateKey44.from(key.reveal())?
    // From a file: `pem.parse(&text)?[0].bytes`.
    mut file: List(u8) = [0x30, 52, 2, 1, 0, 0x30, 11, 6, 9, 0x60, 0x86, 0x48, 1, 0x65, 3, 4, 3, 17]
    file.extend!(&[4, 34, 0x80, 32])
    file.extend!(key.reveal())
    mldsa.PrivateKey44.from_der(&file)? == key
    mldsa.PrivateKey44.from_pem(&str.from(key.pem().reveal()))? == key
    mldsa.PublicKey44.from_pem(&key.public().pem())? == key.public()
    public := mldsa.PublicKey44.from(&key.public().bytes())?
    signature := mldsa.Signature44.from(&key.sign_deterministic(&[]).bytes())?
    public.verifies(&[], &signature)
    mldsa.PublicKey44.from(&[1, 2]) is None
}
```

## std.crypto.slhdsa

SLH-DSA rests on its hash alone, so take it for what has to hold for decades, such as the root of an update. Its keys are small and its signatures large. A `slhdsa.Kind` picks one of the twelve:

| Kinds | Public key | Signature |
|---|---|---|
| `Sha128s`, `Shake128s` | 32 bytes | 7856 bytes |
| `Sha128f`, `Shake128f` | 32 | 17088 |
| `Sha192s`, `Shake192s` | 48 | 16224 |
| `Sha192f`, `Shake192f` | 48 | 35664 |
| `Sha256s`, `Shake256s` | 64 | 29792 |
| `Sha256f`, `Shake256f` | 64 | 49856 |

- Those with `f` sign some ten times faster, in about a tenth of a second. Those with `s` take about a second or more, and have the smaller signatures. Verifying is fast with all of them.
- `slhdsa.PrivateKey.random(kind, &sys.random)`, and `from(kind, &bytes)` for each of the three types. The bytes do not say of which kind they are, so keep it beside them.
- `sign`, `sign_deterministic` and `verifies` are those of ML-DSA.
- [Files with a key](keys.md#keys-in-files), as `openssl genpkey -algorithm SLH-DSA-SHA2-128s` writes them, say the kind, so `from_der` and `from_pem` ask for none.

```test
use std.crypto.slhdsa
use std.lists
use std.testing

test "signed, checked and kept" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    kind := slhdsa.Kind.Sha128f
    key := slhdsa.PrivateKey.random(kind, &source)
    key.str() == "PrivateKey"
    message := "version 2".bytes()
    purpose := "updates".bytes()
    signature := key.sign(&message, &source, context = &purpose)
    signature.bytes().len() == 17_088
    // The other side has the bytes, and knows the kind.
    public := slhdsa.PublicKey.from(kind, &key.public().bytes())?
    given := slhdsa.Signature.from(kind, &signature.bytes())?
    public.verifies(&message, &given, context = &purpose)
    not public.verifies(&message, &given)
    key == slhdsa.PrivateKey.from(kind, key.reveal())?
    // From a file: `pem.parse(&text)?[0].bytes`. 27 is SLH-DSA-SHAKE-128f.
    mut file: List(u8) = [0x30, 48, 0x30, 11, 6, 9, 0x60, 0x86, 0x48, 1, 0x65, 3, 4, 3, 27, 3, 33, 0]
    file.extend!(&[u8(7)].concat(&List.repeat(u8(7), 31)))
    slhdsa.PublicKey.from_der(&file) is Some(_)
    slhdsa.PrivateKey.from_pem(&str.from(key.pem().reveal()))? == key
    slhdsa.PublicKey.from_pem(&key.public().pem())? == key.public()
}
test "the same signature each time" {
    key := slhdsa.PrivateKey.random(slhdsa.Kind.Sha128f, &testing.entropy(2))
    key.sign_deterministic(&[1]).bytes() == key.sign_deterministic(&[1]).bytes()
}
```
