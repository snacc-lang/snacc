# Hashes

SHA-2, SHA-3, BLAKE and SHA-1, for checking that data is unchanged and for building other things. Use SHA-256 where others have to read it, and BLAKE3 for large files of your own. **None of these is for passwords**: they are fast for an attacker too. Use [Argon2id](passwords.md) there. For codes with a key see [HMAC](hmac.md), for checksums the [library index](../README.md).

## Functions

| Function | For data in pieces | Returns |
|---|---|---|
| `sha2.sha256(&bytes)`, `sha384`, `sha512` | `sha2.Sha256`, `Sha384`, `Sha512` | a `Digest(32)`, `Digest(48)` or `Digest(64)` |
| `sha3.sha256(&bytes)`, `sha512` | `sha3.Sha256`, `Sha512` | a `Digest(32)` or `Digest(64)` |
| `blake2.blake2b(&bytes)` | `blake2.Blake2b(n)`, for `n` from 1 to 64 | a `Digest(64)` or `Digest(n)` |
| `blake3.of(&bytes)` | `blake3.Hasher` | a `Digest(32)` |
| `sha3.shake128(&bytes, count)`, `shake256` | `sha3.Shake128`, `Shake256` | `count` bytes, a `List(u8)` |

## How they are called

A module with one algorithm has `of(&bytes)` and `Hasher`: `sha1`, `blake3`, `hmac`, and the checksums. A module whose name leaves the algorithm open names both after it: `sha2.sha256` and `sha2.Sha256`, `blake2.blake2b` and `blake2.Blake2b`. A size that is chosen stands in the type, `Blake2b(32)`, or is the last argument, `shake128(&bytes, count)`.

## Digests and hashers

- `"{digest}"` is its hex digits, and `digest.bytes()` its bytes.
- `Digest.parse(&text)` reads the hex again, and `Digest.from(&bytes)` takes bytes from elsewhere. For another length `parse` returns an `Err` and `from` returns `None`.
- `==` takes the same time however much of a digest matches.
- A hasher has `new()`, `push(&bytes)` and `finish()`, which gives the digest of all pushed so far. A SHAKE has `bytes(count)` instead.
- `wipe()` zeroes what a hasher holds, for when that was secret. HMAC and everything built on it here do this by themselves.
- The BLAKE hashers also wipe themselves when dropped, so they have no `copy()`. The others do not. A wiped hasher is useless: make a new one.
- Longer SHAKE output starts with the shorter output. So two uses of one input need different inputs, not just different lengths.

The keyed and derive functions of [BLAKE2b and BLAKE3](blake.md) are on their own page.

## std.crypto.sha2

```test
use std.crypto.sha2

test "SHA-256" {
    digest := sha2.sha256(&"abc".bytes())
    digest.str()
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    sha2.Digest.parse(&digest.str()) == Ok(digest)
    sha2.Digest.from(&digest.bytes()) == Some(digest)
    mut hasher := sha2.Sha256.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.finish() == digest
}
test "SHA-384" {
    digest := sha2.sha384(&"abc".bytes())
    digest.str()
        == "cb00753f45a35e8bb5a03d699ac65007272c32ab0eded1631a8b605a43ff5bed8086072ba1e7cc2358baeca134c825a7"
    sha2.Digest.parse(&digest.str()) == Ok(digest)
    mut hasher := sha2.Sha384.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.finish() == digest
}
test "SHA-512" {
    digest := sha2.sha512(&"abc".bytes())
    digest.str()
        == "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f"
    sha2.Digest.parse(&digest.str()) == Ok(digest)
    mut hasher := sha2.Sha512.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.finish() == digest
}
```

## std.crypto.sha3

```test
use std.crypto.sha3
use std.encoding.hex

test "SHA3-256" {
    digest := sha3.sha256(&"abc".bytes())
    digest.str()
        == "3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532"
    sha3.Digest.parse(&digest.str()) == Ok(digest)
    mut hasher := sha3.Sha256.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.finish() == digest
}
test "SHA3-512" {
    digest := sha3.sha512(&"abc".bytes())
    digest.str()
        == "b751850b1a57168a5693cd924b6b096e08f621827444f70d884f5d0240d2712e10e116e9192af3c91a7ec57647e3934057340b4cf408d5a56592f8274eec53f0"
    sha3.Digest.parse(&digest.str()) == Ok(digest)
    mut hasher := sha3.Sha512.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.finish() == digest
}
test "SHAKE128" {
    hex.print(&sha3.shake128(&"abc".bytes(), 16)) == "5881092dd818bf5cf8a3ddb793fbcba7"
    mut hasher := sha3.Shake128.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.bytes(1000) == sha3.shake128(&"abc".bytes(), 1000)
}
test "SHAKE256" {
    hex.print(&sha3.shake256(&"abc".bytes(), 16)) == "483366601360a8771c6863080cc4114d"
    mut hasher := sha3.Shake256.new()
    hasher.push(&"a".bytes())
    hasher.push(&"bc".bytes())
    hasher.bytes(1000) == sha3.shake256(&"abc".bytes(), 1000)
}
```

## std.crypto.sha1

`sha1.of(&bytes)` and `sha1.Hasher` give a `Digest(20)`. **SHA-1 is broken.** It is only here for what others still ask for, such as WebSocket and one-time codes. Use it for nothing new.

```test
use std.crypto.sha1

test "for old protocols" {
    "{sha1.of(&"abc".bytes())}" == "a9993e364706816aba3e25717850c26c9cd0d89d"
}
```
