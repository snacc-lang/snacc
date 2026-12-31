# Hashes

Hashes, codes with a key and keys out of a secret. For the rest of `std.crypto` see [crypto](crypto.md), and for checksums [encoding](encoding.md).

## Hashes
| Function | Type for what comes in pieces | Gives |
|---|---|---|
| `sha2.sha256(&bytes)`, `sha384`, `sha512` | `sha2.Sha256`, `Sha384`, `Sha512` | a `Digest(32)`, `Digest(48)` or `Digest(64)` |
| `sha3.sha256(&bytes)`, `sha512` | `sha3.Sha256`, `Sha512` | a `Digest(32)` or `Digest(64)` |
| `blake2.blake2b(&bytes)` | `blake2.Blake2b(n)`, for `n` from 1 to 64 | a `Digest(64)` or `Digest(n)` |
| `blake3.of(&bytes)` | `blake3.Hasher` | a `Digest(32)` |
| `sha3.shake128(&bytes, count)`, `shake256` | `sha3.Shake128`, `Shake256` | `count` bytes, a `List(u8)` |

- In `"{digest}"` stand its hex digits, `digest.bytes()` gives its bytes, `Digest.parse(&text)` reads the digits again, and `Digest.from(&bytes)` takes bytes that came from somewhere. Both give `None` for another length. `==` takes the same time however much of one is right.
- The types have `new()`, `push!(&bytes)` and `finish()`, which gives the digest of all that came so far. A SHAKE has `bytes(count)` instead.
- `wipe!()` writes zeros over what one of them holds, for when that was a secret. HMAC and all that is built on it here do that by themselves. Nothing wipes itself when it is dropped, and what was wiped gives nothing of use any more: begin a new one.
- More bytes of a SHAKE begin with the same ones, so two uses of one input need different inputs, and not different lengths.
- `sha1.sha1(&bytes)` and `sha1.Sha1` give a `Digest(20)`. **SHA-1 is broken**: it is there for what others still ask for, such as WebSocket and one-time codes, and for nothing new.
- `blake2.Blake2b.keyed(&key)` takes a key of 1 to 64 bytes and then gives a code, as HMAC does. The size is a part of the hash: a digest of 32 bytes is not the beginning of one of 64.
- `blake3.Hasher.keyed(&key)` takes a `Key(32)` and gives a code. `hasher.bytes(count)` gives as many bytes as are asked for, as a SHAKE does, and `finish()` the first 32.
- `key: keys.Key(32) = blake3.derive(&secret, "example.org 2026-12-30 sessions")` makes a key for one use out of a secret that is a good key already. For any other secret take `hkdf`. The text says which use, and has to be written in the program and not come from outside.
- Take SHA-256 where others have to read it, and BLAKE3 for large files of your own. BLAKE3 is not a standard of NIST.
- None of these is for passwords: all of them are fast, for an attacker too. For those there is [Argon2id](#passwords).

## HMAC
`hmac.of(sha2.Sha256.new, &key, &bytes)` is the `Digest` that only who has the key can make. The first argument says which hash. `hmac.Hasher.new(sha2.Sha256.new, &key)` is the same for pieces. Any type that fits `hmac.Hash` can be given, here and in `hkdf`, also a hash of your own: its `block()` is how many bytes it takes at once, and its `finish()` gives `hmac.Digest.of(bytes)`, from an `Array(u8, size)`. `hasher.again()` is one more with the same key and all that came so far.

Compare two of them as digests, with `==`. Two strings or lists stop at the first difference, and that tells an attacker how far a guess was right.

## HKDF
`key: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &salt, &context)` makes a key out of what is secret and no good key, such as what two sides agreed on. The type says how long it is, 255 digests at most. Another `context` gives one that says nothing of the first, so one secret is enough for many keys. `salt` can be known to everybody, and empty.

`extract(hash, &secret, &salt)` and `expand(hash, &key, &context)` are its halves, for protocols that keep what is between them.

## Passwords
Who steals a list of passwords tries billions of guesses. With Argon2id each of them costs memory and time.

- `password` is a [`Secret`](secret.md), so no text or log shows it.
- `argon2.stored(&password, &sys.random)` gives the line to keep, `$argon2id$v=19$m=65536,t=3,p=4$..`, with a random salt in it. Other programs read it too.
- `argon2.matches(&line, &password)` is `Ok(True)` when the line was made from this password. The error is an `argon2.Refusal`: `Unreadable` for what is no such line, and `TooCostly` for one that asks for more than 1 GiB, 16 passes or 64 lanes. Another `most = argon2.Cost(..)` allows more, or less.
- `key: keys.Key(32) = argon2.of(&password, &salt)` makes a key, to encrypt a file with a password. `salt` has at least 8 bytes, better 16 random ones, and is kept beside the file. A `secret` that is kept elsewhere and `associated` bytes can go in as well.

All take an `argon2.Cost(memory = 0x1_0000, passes = 3, lanes = 4)`, `memory` in KiB. The default is what RFC 9106 asks for where memory is short: 64 MiB, and on a laptop of 2020 about a tenth of a second or two. More memory is better than more passes. Whoever changes it can still read old lines, since each says what it cost.

- `matches` takes as much memory and time as the line says, up to `most`. For lines that come from strangers set it to what you can spare.
- A server that checks many passwords at once needs the memory for each of them.
- All but the first half of the first pass reads places that depend on the password, as the standard has it. Someone who watches the caches of the same computer learns something of the password, but not from a distance.
