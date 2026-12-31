# std.crypto.keys

`keys.Key(32)` is 32 secret bytes. All here that gives a secret gives one, and what takes a key takes one.

- `Key.random(&sys.random)` makes one. `Key.from(&bytes)` takes bytes that `hkdf` or a random source gave, never a password as it is, and gives `None` for another length.
- `key.reveal()` lends them, to use them somewhere or to keep them. Whoever copies them has a list as any other, which nobody wipes.
- It writes zeros over its bytes when it is freed. In `"{key}"` stands `Key`, and `==` takes the same time however much of one is right. `hash.of` gives the same for all keys. So it is with every type here that holds a secret: a private key, a hasher or a `Scalar`.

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

Programs like OpenSSL keep a private key as PEM, which [`pem.parse(&text)`](../network/x509.md#stdcryptopem) turns into blocks. `PrivateKey.from_der(&block.bytes)` reads one: PKCS #8, `BEGIN PRIVATE KEY`, and for `ecdh`, `ecdsa`, `secp256k1` and `rsa` also the older `BEGIN EC PRIVATE KEY` and `BEGIN RSA PRIVATE KEY`. It gives `None` for a key of another kind or curve, for a key with a password (`BEGIN ENCRYPTED PRIVATE KEY`), for a curve written out instead of named, and for [sizes that `rsa` does not have](rsa.md). It also gives `None` for a public key in a file that is not its own, and for a file that is no key. The text and the blocks are not wiped.

`PublicKey.from_der(&block.bytes)` reads what stands in `BEGIN PUBLIC KEY`, and gives `None` in the same cases. A point of a curve has to be in its long form. Both are in `ed25519`, `ed448`, `x25519`, `x448`, `ecdsa`, `ecdh`, `secp256k1`, `rsa` and `mldsa`.
