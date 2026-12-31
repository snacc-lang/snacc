# std.crypto.blake2 and std.crypto.blake3

```test
use std.crypto.blake2
use std.strings

test "BLAKE2b" {
    digest := blake2.blake2b(&"abc".bytes())
    digest.str().starts_with("ba80a53f981c4d0d6a2797b69f12f6e94c212f14685ac4b74b12bb6fdbffa2d1")
    blake2.Digest.parse(&digest.str()) == Some(digest)
    mut hasher: blake2.Blake2b(32) = blake2.Blake2b.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.finish().str() == "bddd813c634239723171ef3fee98579b94964e3bb1cb3e427262c8c068d52319"
}
test "of who has the key" {
    mut code: blake2.Blake2b(32) = blake2.Blake2b.keyed(&"a key of any length".bytes())
    code.push!(&"abc".bytes())
    tag := code.finish()
    code.wipe!()
    mut other: blake2.Blake2b(32) = blake2.Blake2b.keyed(&"another key".bytes())
    other.push!(&"abc".bytes())
    tag != other.finish()
}
```

## Example

```test
use std.crypto.blake3
use std.crypto.keys

test "BLAKE3" {
    digest := blake3.of(&"abc".bytes())
    digest.str() == "6437b3ac38465133ffb63b75273a8db548c558465d79db03fd359c6cd5bd9d85"
    blake3.Digest.parse(&digest.str()) == Some(digest)
    mut hasher := blake3.Hasher.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.finish() == digest
    hasher.bytes(100).len() == 100
}
test "with a key" {
    // `keys.Key.random(&sys.random)` in a program.
    secret := List.repeat(u8(7), 32)
    key: keys.Key(32) = blake3.derive(&secret, "example.org 2026-12-30 codes")
    other: keys.Key(32) = blake3.derive(&secret, "example.org 2026-12-30 files")
    key != other
    mut code := blake3.Hasher.keyed(&key)
    code.push!(&"abc".bytes())
    tag := code.finish()
    code.wipe!()
    tag != blake3.of(&"abc".bytes())
}
```
