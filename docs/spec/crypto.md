# Cryptography

Hashes and what is made of them. Everything here is ordinary snacc, held against the vectors of NIST and of Wycheproof.

| Module | Is |
|---|---|
| `std.crypto.sha2` | SHA-256, SHA-384 and SHA-512, FIPS 180-4 |
| `std.crypto.sha3` | SHA3-256, SHA3-512, SHAKE128 and SHAKE256, FIPS 202 |
| `std.crypto.hmac` | HMAC, RFC 2104: whether a message comes from who has the key |
| `std.crypto.hkdf` | HKDF, RFC 5869: keys out of one secret |
| `std.crypto.constant` | comparing, choosing and wiping without a trace of the numbers |

## Hashes
| Function | Type for what comes in pieces | Gives |
|---|---|---|
| `sha2.sha256(&bytes)`, `sha384`, `sha512` | `sha2.Sha256`, `Sha384`, `Sha512` | a `Digest(32)`, `Digest(48)` or `Digest(64)` |
| `sha3.sha256(&bytes)`, `sha512` | `sha3.Sha256`, `Sha512` | a `Digest(32)` or `Digest(64)` |
| `sha3.shake128(&bytes, count)`, `shake256` | `sha3.Shake128`, `Shake256` | `count` bytes, a `List(u8)` |

- In `"{digest}"` stand its hex digits, `digest.bytes` is an `Array` of its bytes, and `Digest.parse(&text)` reads the digits again. `==` takes the same time however much of one is right.
- The types have `new()`, `push!(&bytes)` and `finish()`, which gives the digest of all that came so far. That of a SHAKE is `finish(count)`.
- More bytes of a SHAKE begin with the same ones, so two uses of one input need different inputs, and not different lengths.
- No hash here is for passwords: all of them are fast, for an attacker too.

## HMAC
`hmac.of(sha2.Sha256.new, &key, &bytes)` is the `Digest` that only who has the key can make. The first argument says which hash. `hmac.Hasher.new(sha2.Sha256.new, &key)` is the same for pieces. Any type that fits `hmac.Hash` can be given. Its `block()` is how many bytes it takes at once.

Compare two of them as digests, with `==`. Two strings or lists stop at the first difference, and that tells an attacker how far a guess was right.

## HKDF
`hkdf.of(sha2.Sha512.new, &secret, &salt, &context, count)` gives `count` bytes. Another `context` gives bytes that say nothing of the first ones, so one secret is enough for many keys. `salt` can be known to everybody, and empty. More than 255 digests panic.

`extract(hash, &secret, &salt)` and `expand(hash, &key, &context, count)` are its halves, for protocols that keep what is between them.

## Constant time
How long a program takes tells others about its secrets, when a branch or a place in memory depends on one. `std.crypto.constant` has what is needed instead, for those who write such code themselves.

A `Choice` is a yes or no that no `if` takes. It is made by comparing, and only `reveal()` turns it into a `bool`. Whoever branches on that shows it, so it is for what is public anyway, such as whether a message was genuine.

| Function | Gives |
|---|---|
| `equal(a, b)`, `less(a, b)`, `zero(n)` | a `Choice`, for integers of one type |
| `equal_bytes(&a, &b)`, `zero_bytes(&a)` | the same for a `List(u8)`. Two of different lengths are not equal, and that shows |
| `less_bytes(&a, &b)` | the same, as numbers whose first byte is the highest. Different lengths panic |
| `Choice.of(yes)` | a `Choice` of a `bool` that is public |
| `one.and(&other)`, `or`, `xor`, `one.not()` | a `Choice` |
| `select(&choice, a, b)` | `a` when it holds, else `b` |
| `swap(&choice, &var a, &var b)` | exchanges two integers when it holds |
| `select_item(&table, index)` | the item with a secret number. It reads the whole table, and gives 0 when there is none |
| `wipe(&var n)`, `wipe_bytes(&var bytes)` | writes zeros that the compiler does not leave out |

`wipe` reaches the value that it is given, and no copy. Registers, a value that was put together before it got its name, and the old memory of a list that grew keep theirs.

## Secrets and time
What runs, and where it reads and writes, does not depend on a key, a secret or the bytes that are hashed. It depends on how many there are. The suite looks at that: it runs each function with several secrets under valgrind, compares every instruction and every address, and refuses a division on the way.

That holds for the functions here, on Linux, on x86-64 and ARM, for the secrets that were tried. The programs for macOS and Windows are made by the same compiler and are not looked at. **Nobody looks at your program**: a secret that it compares with `==` as a list, branches on or uses as an index shows in its time.

## What is not here
MD5, SHA-1, RSA and TLS. The first two are broken, and a format that still asks for SHA-1, as websockets do, needs a package.
