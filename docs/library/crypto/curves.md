# The other curves

**Take [`ed25519` and `x25519`](README.md) when the choice is yours.** They are faster, and less can go wrong with them. These are for what others ask for: certificates, TLS, hardware keys, Bitcoin.

| Module | What it is |
|---|---|
| `std.crypto.x448`, `std.crypto.ed448` | X25519 and Ed25519 on a larger curve, RFC 7748 and RFC 8032 |
| `std.crypto.ecdh` | Agreement on a secret on P-256, P-384 and P-521 |
| `std.crypto.ecdsa` | Signatures on the same curves, with SHA-256, SHA-384 and SHA-512 |
| `std.crypto.secp256k1` | ECDSA on secp256k1 with SHA-256 |
| `std.crypto.schnorr` | Schnorr signatures on secp256k1, BIP 340 |

The types of `ecdh` and `ecdsa` carry the size of the curve, as `ecdsa.PrivateKey256`, `ecdh.PublicKey384` or `ecdsa.Signature521`. A key or a signature of one curve does not fit another, and a key for `ecdh` does not sign.

## Keys of the others
`random(&sys.random)`, `from(&bytes)`, `reveal()` and `public()` are those of the other keys. A private key is a number with its high byte first, of 32, 48 or 66 bytes, and `from` gives `None` for 0 and for one that is too large. Those of `ecdh`, `ecdsa` and `secp256k1` also come [from files](keys.md#keys-in-files).

`PublicKey256.from` takes both forms of SEC 1: x and y behind a 4, or x alone behind a 2 or a 3. It gives `None` for what is no point of the curve. `bytes()` gives the long form and `short()` the other. A key of `schnorr` is x alone, 32 bytes.

## Agreement
`key.shared(&public)` gives the x of the common point as a `Key` of 32, 48 or 66 bytes. As with X25519 it is no key yet, so give it to `hkdf`, and it does not say who the other side is. There is no `None`: every point that `from` lets through is a good one.

## Signatures
| | |
|---|---|
| `key.sign(&message, &sys.random)` | another signature each time |
| `key.sign_deterministic(&message)` | the same one each time, by RFC 6979. Prefer the first: a fault in the computer while it signs can give the key away with this one |
| `public.verifies(&message, &signature)` | whether that key signed exactly this message |
| `signature.der()`, `Signature256.from_der(&bytes)` | the form of certificates and TLS. `None` for what is written in any other way than the shortest |
| `signature.bytes()`, `Signature256.from(&bytes)` | the plain form, both numbers one behind the other, as JWT has it |

- **The random bytes are a help and no need.** The number that must never come twice is made of the key, the message and these bytes. With a bad source it is as good as `sign_deterministic`.
- **Whoever has a signature of `ecdsa` can make a second one** for the same message, without the key. So do not use a signature as the name of something. With `secp256k1` and `schnorr` there is only one form.
- The message is hashed here. There is no function for a hash that is already there, such as Ethereum's Keccak.

## std.crypto.ecdh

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
