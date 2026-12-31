# std.crypto.keys

`keys.Key(32)` is 32 secret bytes. Every function here that returns a secret returns one, and every function that takes a key takes one.

- `Key.random(&sys.random)` makes one.
- `Key.from(&bytes)` takes bytes from `hkdf` or a random source, **never a password as it is**, and returns `None` for another length.
- `key.reveal()` lends the bytes, to use or store them. A copy is a plain list that nobody wipes.

Every type here that holds a secret (a key, a private key, a hasher, a `Scalar`) behaves the same:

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

Programs like OpenSSL store keys as PEM, which [`pem.parse(&text)`](../network/x509.md#stdcryptopem) turns into blocks.

- `PrivateKey.from_der(&block.bytes)` reads PKCS #8 (`BEGIN PRIVATE KEY`). For `ecdh`, `ecdsa`, `secp256k1` and `rsa` it also reads the older `BEGIN EC PRIVATE KEY` and `BEGIN RSA PRIVATE KEY`.
- `PublicKey.from_der(&block.bytes)` reads `BEGIN PUBLIC KEY`. A curve point has to be in its long form.

Both exist in `ed25519`, `ed448`, `x25519`, `x448`, `ecdsa`, `ecdh`, `secp256k1`, `rsa` and `mldsa`. They return `None` for:

- a key of another kind or curve
- a key with a password (`BEGIN ENCRYPTED PRIVATE KEY`)
- a curve written out instead of named
- [sizes that `rsa` does not support](rsa.md#keys-that-are-refused)
- a public key inside a private key file that does not belong to it
- a file that is no key

The text and the blocks are not wiped.
