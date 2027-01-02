# std.crypto.blake2 and std.crypto.blake3

BLAKE2b and BLAKE3 hash data, with or without a key. BLAKE3 is fast for much data, but it is not a NIST standard. The types work like the other [hashes](hashes.md).

- `blake2.blake2b(&bytes)` gives a `Digest(64)`. `blake2.Blake2b(n)`, for `n` from 1 to 64, gives a `Digest(n)`.
- `blake2.Blake2b.keyed(&key)` takes a `Secret` or a `Key` of 1 to 64 bytes and then gives a code, as HMAC does.
- The size is part of the hash: a 32-byte digest is not the start of a 64-byte one.

```test
use std.crypto.blake2
use std.secret.Secret
use std.strings

test "BLAKE2b" {
    digest := blake2.blake2b(&"abc".bytes())
    digest.str().starts_with("ba80a53f981c4d0d6a2797b69f12f6e94c212f14685ac4b74b12bb6fdbffa2d1")
    blake2.Digest.parse(&digest.str()) == Ok(digest)
    mut hasher: blake2.Blake2b(32) = blake2.Blake2b.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.finish().str() == "bddd813c634239723171ef3fee98579b94964e3bb1cb3e427262c8c068d52319"
}
test "of who has the key" {
    mut code: blake2.Blake2b(32) = blake2.Blake2b.keyed(&Secret.from("a key of any length".bytes()))
    code.push(&"abc".bytes())
    tag := code.finish()
    code.wipe()
    mut other: blake2.Blake2b(32) = blake2.Blake2b.keyed(&Secret.from("another key".bytes()))
    other.push(&"abc".bytes())
    tag != other.finish()
}
```

## std.crypto.blake3

- `blake3.of(&bytes)` and `blake3.Hasher` give a `Digest(32)`.
- `blake3.Hasher.keyed(&key)` takes a `Key(32)` and gives a code.
- `hasher.bytes(count)` gives as many bytes as you ask for, like a SHAKE, and `finish()` the first 32.
- `key: keys.Key(32) = blake3.derive(&secret, "example.org 2026-12-30 sessions")` derives a key for one use from a secret that is already a good key. For other secrets use `hkdf`. The string names the use, and should be written in the program, not come from outside.

```test
use std.crypto.blake3
use std.crypto.keys
use std.secret.Secret

test "BLAKE3" {
    digest := blake3.of(&"abc".bytes())
    digest.str() == "6437b3ac38465133ffb63b75273a8db548c558465d79db03fd359c6cd5bd9d85"
    blake3.Digest.parse(&digest.str()) == Ok(digest)
    mut hasher := blake3.Hasher.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.finish() == digest
    hasher.bytes(100).len() == 100
}
test "with a key" {
    // `keys.Key.random(&sys.random)` in a program.
    secret := Secret.from(List.repeat(u8(7), 32))
    key: keys.Key(32) = blake3.derive(&secret, "example.org 2026-12-30 codes")
    other: keys.Key(32) = blake3.derive(&secret, "example.org 2026-12-30 files")
    key != other
    mut code := blake3.Hasher.keyed(&key)
    code.push(&"abc".bytes())
    tag := code.finish()
    code.wipe()
    tag != blake3.of(&"abc".bytes())
}
```
