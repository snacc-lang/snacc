# The other curves

Curves that others ask for: certificates, TLS, hardware keys, Bitcoin. **When the choice is yours, take [`ed25519`](signatures.md) and [`x25519`](agreement.md).** They are faster, and less can go wrong with them.

| Module | What it is |
|---|---|
| `std.crypto.x448`, `std.crypto.ed448` | X25519 and Ed25519 on a larger curve, RFC 7748 and RFC 8032 |
| `std.crypto.ecdh` | Agreement on a secret on P-256, P-384 and P-521 |
| `std.crypto.ecdsa` | Signatures on the same curves, with SHA-256, SHA-384 and SHA-512 |
| `std.crypto.secp256k1` | ECDSA on secp256k1 with SHA-256 |
| `std.crypto.schnorr` | Schnorr signatures on secp256k1, BIP 340 |

The types of `ecdh` and `ecdsa` carry the size of the curve, as `ecdsa.PrivateKey256`, `ecdh.PublicKey384` or `ecdsa.Signature521`. A key or a signature of one curve does not fit another, and a key for `ecdh` does not sign.

## Keys

These keys have `random(&sys.random)`, `from(&bytes)`, `reveal()` and `public()`, like the others.

- A private key is a big-endian number of 32, 48 or 66 bytes. `from` returns `None` for 0 and for one that is too large.
- `ecdh`, `ecdsa` and `secp256k1` keys can also be read [from files](keys.md#keys-in-files).
- `PublicKey256.from` takes both SEC 1 forms: x and y after a 4, or x alone after a 2 or 3. It returns `None` for what is not on the curve. `bytes()` gives the long form, `short()` the short one.
- A `schnorr` key is x alone, 32 bytes.

## std.crypto.ecdh

`key.shared(&public)` gives the x of the common point as a `Key` of 32, 48 or 66 bytes. As with X25519 it is not a key yet, so give it to `hkdf`, and it does not say who the other side is. It never returns `None`: every point that `from` accepts is good.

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

## std.crypto.ecdsa

These functions are also those of `secp256k1` and `schnorr`.

| Function | Does |
|---|---|
| `key.sign(&message, &sys.random)` | gives another signature each time |
| `key.sign_deterministic(&message)` | gives the same one each time, by RFC 6979 |
| `public.verifies(&message, &signature)` | whether that key signed exactly this message |
| `signature.der()`, `Signature256.from_der(&bytes)` | the form of certificates and TLS. `None` for anything but the shortest encoding |
| `signature.bytes()`, `Signature256.from(&bytes)` | the plain form, both numbers one after the other, as in JWT |

- **Prefer `sign`**: a hardware fault during `sign_deterministic` can leak the key. The random bytes only help. The secret number is made of the key, the message and these bytes, so a bad source is as good as `sign_deterministic`.
- **Anyone with an `ecdsa` signature can make a second one** for the same message, without the key. So do not use a signature as an identifier. `secp256k1` and `schnorr` signatures have only one form.
- The message is hashed for you. There is no function for a hash you already have, such as Ethereum's Keccak.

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
