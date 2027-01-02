# std.crypto.keys

`keys.Key(32)` is 32 secret bytes. Every function here that returns a secret returns one, and every function that takes a key takes one.

- `Key.random(&sys.random)` makes one.
- `Key.from(&bytes)` takes bytes from `hkdf` or a random source, **never a password as it is**, and returns `None` for another length.
- `keys.Shared(n)` is what [`x25519`](agreement.md), `x448` and `ecdh` give. No cipher takes it: `hkdf` makes a key of it. ML-KEM and X-Wing give a `Key(32)`.
- `key.reveal()` lends the bytes, to use or store them. A copy is a plain list that nobody wipes.

Every type here that holds a secret (a key, a private key, a `Scalar`) behaves the same:

- It zeroes its bytes when freed.
- `"{key}"` shows `Key`.
- `==` takes the same time however much matches.
- `hash.of` gives the same value for all keys.

## Example

```test
use std.crypto.keys
use std.testing

test "made and kept" {
    // `sys.random` in a program.
    key: keys.Key(32) = keys.Key.random(&testing.entropy(1))
    key.str() == "Key"
    keys.Key.from(key.reveal())? == key
    wrong: Option(keys.Key(16)) = keys.Key.from(key.reveal())
    wrong == None
}
```

## Keys in files

Every asymmetric key type of `std.crypto` is read and written in the same way, and byte for byte as OpenSSL writes it:

| | Public key | Private key |
|---|---|---|
| its own bytes | `T.from(&bytes)`, `bytes()` | `T.from(&bytes)`, `reveal()` |
| DER | `T.from_der(&bytes)`, `der()` | `T.from_der(&bytes)`, `der()` |
| PEM, which is DER as text | `T.from_pem(&text)`, `pem()` | `T.from_pem(&bytes)`, `pem()` |

- `from` returns an `Option`, and the others a `Result` with a `keys.Refusal`: `Locked` for a key with a password on it, which `openssl pkey` takes off, `OtherKind(what)` for another key or a certificate, and `Unreadable` for a damaged or weak one.
- `from_pem` takes the first block that fits, and ignores text around it.
- `der()` of a public key is a SubjectPublicKeyInfo (`BEGIN PUBLIC KEY`), and that of a private key is PKCS #8 (`BEGIN PRIVATE KEY`).
- **A private key comes out as a [`Secret`](secret.md)**: it cannot be printed, and only its `reveal()` gives the bytes, which is the word to search for in a program. What `reveal` lends is not wiped once you copy it, and a file is as secret as whoever may read it.
- **A private key is read from the bytes of its file**, as `sys.fs.read` gives them, and not from a `str`, which nobody can wipe.
- The older `BEGIN EC PRIVATE KEY`, `BEGIN RSA PRIVATE KEY` and `BEGIN RSA PUBLIC KEY` are read too, and never written.

[RSA](rsa.md) has no bytes of its own: `PublicKey.from(&modulus, exponent)` and `parts()` are its two numbers. [SLH-DSA](signatures.md) has several kinds, and `from` asks for it.

They refuse:

- a key of another kind or curve
- a key with a password (`BEGIN ENCRYPTED PRIVATE KEY`)
- a curve written out instead of named, or a curve point in its short form
- [sizes that `rsa` does not support](rsa.md#keys-that-are-refused)
- a public key inside a private key file that does not belong to it
- a file that is no key

A package with keys of its own says the same with `std.crypto.refusals`. `checked` takes what the package read, or `None`, and the bytes to look for a reason in:

```test
use std.crypto.ed25519
use std.crypto.keys
use std.crypto.refusals
use std.testing

// Of secp256k1, as DER has it.
curve: List(u8) = [0x2B, 0x81, 4, 0, 10]
opened := (file: &List(u8)) -> Result(int, keys.Refusal) {
    key: Option(int) = None
    refusals.checked(key, file, True, &curve)
}

test "another key" {
    file := ed25519.PrivateKey.random(&testing.entropy(1)).der()
    opened(file.reveal()) == Err(keys.OtherKind("a private key of Ed25519"))
}
```

There is no JSON Web Key here, since it is JSON with rules about its use. `parts()` and `bytes()` give what belongs into one.

```test
use std.crypto.ed25519
use std.crypto.keys
use std.strings
use std.testing

test "a key as a file" {
    key := ed25519.PrivateKey.random(&testing.entropy(1))
    public := key.public().pem()
    public.starts_with("-----BEGIN PUBLIC KEY-----\n")
    ed25519.PublicKey.from_pem(&public)? == key.public()
    secret := key.pem()
    // In a program: `sys.fs.write("key.pem", secret.reveal())`, for a file that only you can read.
    ed25519.PrivateKey.from_pem(secret.reveal())? == key
    // The one is not taken for the other.
    text := str.from(secret.reveal())
    text.starts_with("-----BEGIN PRIVATE KEY-----\n") and ed25519.PublicKey.from_pem(&text) is Err(_)
    ed25519.PrivateKey.from_pem(&public.bytes()) == Err(keys.OtherKind("a public key"))
}
```
