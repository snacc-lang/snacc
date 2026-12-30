# Cryptography

Hashes, codes, keys and sealed messages. Everything here is ordinary snacc, held against the vectors of NIST and of Wycheproof.

| Module | Is |
|---|---|
| `std.crypto.sha2` | SHA-256, SHA-384 and SHA-512, FIPS 180-4 |
| `std.crypto.sha3` | SHA3-256, SHA3-512, SHAKE128 and SHAKE256, FIPS 202 |
| `std.crypto.hmac` | HMAC, RFC 2104: whether a message comes from who has the key |
| `std.crypto.hkdf` | HKDF, RFC 5869: keys out of one secret |
| `std.crypto.keys` | secret bytes that are wiped when nobody has them any more |
| `std.crypto.chacha` | ChaCha20-Poly1305, RFC 8439, and XChaCha20-Poly1305: messages that others can neither read nor change |
| `std.crypto.x25519` | X25519, RFC 7748: two sides agree on a secret |
| `std.crypto.ed25519` | Ed25519, RFC 8032: signatures |
| `std.crypto.mlkem` | ML-KEM, FIPS 203: a secret for the holder of a key, safe from quantum computers too |
| `std.crypto.xwing` | X-Wing, version 11 of the draft: ML-KEM-768 and X25519 in one |
| `std.crypto.mldsa` | ML-DSA, FIPS 204: signatures, safe from quantum computers too |
| `std.crypto.slhdsa` | SLH-DSA, FIPS 205: signatures that need nothing but a good hash |
| `std.crypto.constant` | comparing, choosing and wiping without a trace of the numbers |

## Hashes
| Function | Type for what comes in pieces | Gives |
|---|---|---|
| `sha2.sha256(&bytes)`, `sha384`, `sha512` | `sha2.Sha256`, `Sha384`, `Sha512` | a `Digest(32)`, `Digest(48)` or `Digest(64)` |
| `sha3.sha256(&bytes)`, `sha512` | `sha3.Sha256`, `Sha512` | a `Digest(32)` or `Digest(64)` |
| `sha3.shake128(&bytes, count)`, `shake256` | `sha3.Shake128`, `Shake256` | `count` bytes, a `List(u8)` |

- In `"{digest}"` stand its hex digits, `digest.bytes` is an `Array` of its bytes, `Digest.parse(&text)` reads the digits again, and `Digest.from(&bytes)` takes bytes that came from somewhere. Both give `None` for another length. `==` takes the same time however much of one is right.
- The types have `new()`, `push!(&bytes)` and `finish()`, which gives the digest of all that came so far. That of a SHAKE is `finish(count)`.
- `wipe!()` writes zeros over what one of them holds, for when that was a secret. HMAC and all that is built on it here do that by themselves.
- More bytes of a SHAKE begin with the same ones, so two uses of one input need different inputs, and not different lengths.
- No hash here is for passwords: all of them are fast, for an attacker too.

## HMAC
`hmac.of(sha2.Sha256.new, &key, &bytes)` is the `Digest` that only who has the key can make. The first argument says which hash. `hmac.Hasher.new(sha2.Sha256.new, &key)` is the same for pieces. Any type that fits `hmac.Hash` can be given. Its `block()` is how many bytes it takes at once. `hasher.again()` is one more with the same key and all that came so far.

Compare two of them as digests, with `==`. Two strings or lists stop at the first difference, and that tells an attacker how far a guess was right.

## Keys
`keys.Key(32)` is 32 secret bytes. All here that gives a secret gives one, and what takes a key takes one.

- `Key.random(&sys.random)` makes one. `Key.from(&bytes)` takes bytes that `hkdf` or a random source gave, never a password as it is, and gives `None` for another length.
- `key.bytes()` lends them, to use them somewhere or to keep them. Whoever copies them has a list as any other, which nobody wipes.
- It writes zeros over its bytes when it is freed. In `"{key}"` stands `Key`, and `==` takes the same time however much of one is right. `bits.hash` gives the same for all keys.

## HKDF
`key: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &salt, &context)` makes a key out of what is secret and no good key, such as what two sides agreed on. The type says how long it is, 255 digests at most. Another `context` gives one that says nothing of the first, so one secret is enough for many keys. `salt` can be known to everybody, and empty.

`extract(hash, &secret, &salt)` and `expand(hash, &key, &context)` are its halves, for protocols that keep what is between them.

## Sealed messages
| | With `chacha.Nonce` | With `chacha.XNonce` |
|---|---|---|
| Algorithm | ChaCha20-Poly1305 | XChaCha20-Poly1305 |
| Nonce | 12 bytes, which have to be counted | 24 bytes, which can be random |
| For | protocols that ask for it, and connections that count their messages | everything else |

`chacha.seal(&key, &nonce, &message, associated)` gives the message, encrypted with a `Key(32)`, and 16 bytes behind it. `chacha.open(&key, &nonce, &sealed, associated)` gives the message again, or `Err(chacha.Unauthentic)` for anything that was changed or made with something else, and then none of its bytes. What is shorter than 16 bytes is `Err(chacha.TooShort)`. `associated` is what both sides know anyway, such as a number or a name. It is not encrypted, but it has to be the same.

- **Two messages with one key and one nonce give away both.** `chacha.Nonce.number(n)` is for whoever counts, and `chacha.XNonce.random(&sys.random)` for whoever does not. `nonce.bytes()` goes along with the message and is no secret.
- **Whoever counts needs a key for each direction, and a new one after each start**, or the same number comes twice. `hkdf` makes them, with the direction in its context.
- Use a key with one of the two nonces, not with both.

ChaCha20 alone is not offered: without the tag a message can be changed bit by bit, and nobody notices.

## Key agreement
Each side has an `x25519.PrivateKey` and gives the other one its `key.public()`. `key.shared(&other)` is then the same `Key(32)` on both sides, and whoever listened cannot work them out.

- **They are no key yet.** `hkdf.of(hash, shared.bytes(), &salt, &context)` makes one, with both public keys in `context`.
- `shared` gives `None` for a public key of low order. Such a key makes zeros of every private key, so no honest side has one.
- **It does not say who the other side is.** Somebody in between can agree with both. A signature over the public keys tells that apart.

## Key encapsulation
ML-KEM does what X25519 does, in one direction, and no quantum computer is known to break it. Whoever wants a secret with the holder of a key makes one with the public key, and sends the ciphertext:

| | |
|---|---|
| `mlkem.DecapsulationKey768.random(&sys.random)` | the private key. `bytes()` gives the 64 bytes to keep |
| `key.public()`, `EncapsulationKey768.from(&bytes)` | the public one. `None` when it is not one in the standard's form |
| `public.encapsulate(&sys.random)` | an `Encapsulation`: `secret`, a `Key(32)`, and `ciphertext`, which is sent |
| `key.decapsulate(&ciphertext)` | the same `secret`. `None` for another length |

- There are three sizes, `512`, `768` and `1024`, and a key of one does not fit another. Take 768 when nobody asks for another one.
- **A ciphertext that is wrong gives other bytes, and no error.** The standard wants that. The two sides notice when what they encrypt with it does not open.
- `DecapsulationKey768.from` also takes the long form of 2400 bytes that other programs keep, and looks whether its public half is one and has the hash that stands behind it.
- The `secret` can be a key as it is. It does not say who the other side is, as with X25519.

ML-KEM is young. `std.crypto.xwing` joins ML-KEM-768 and X25519, and its secret is safe as long as one of the two is: **take it when both sides are yours**. It is used in the same way, with `xwing.DecapsulationKey`, whose `bytes()` are 32, and `xwing.EncapsulationKey`. Its public key has 1216 bytes and its ciphertext 1120. It is a draft, and a later version of it could give other bytes.

## Signatures
`key.sign(&message)` with an `ed25519.PrivateKey` gives a `Signature`, and `public.verifies(&message, &signature)` says whether that key signed exactly this message. The same message gives the same signature, and nothing random is asked for.

What counts as right is told by few libraries in the same way, so here it is in full:

- S has to be below the order of the base point, or one signature would have several forms.
- A public key has to be a point in its only form. `PublicKey.from` gives `None` for others, and for one of low order, which would fit nearly every message.
- `S B - k A` has to give the bytes of R, without the factor of 8 that RFC 8032 allows as well. An R of low order is refused.

These are the rules of libsodium. Signatures of an honest key hold by those of every library.

`PrivateKey.from(&bytes)` takes the 32 bytes that RFC 8032 calls the private key. Some programs keep 64: these and the public key behind them.

## Signatures that a quantum computer does not forge
ML-DSA is used like Ed25519, with larger keys and signatures:

| Types | Public key | Signature |
|---|---|---|
| `mldsa.PrivateKey44`, `PublicKey44`, `Signature44` | 1312 bytes | 2420 bytes |
| `mldsa.PrivateKey65`, `PublicKey65`, `Signature65` | 1952 | 3309 |
| `mldsa.PrivateKey87`, `PublicKey87`, `Signature87` | 2592 | 4627 |

- `key.sign(&message, &sys.random)` gives another signature each time. `key.sign_deterministic(&message)` asks for nothing random. Prefer the first: a fault in the computer while it signs can give the key away with the second.
- Both, and `verifies`, take a `context` of at most 255 bytes at the end. A signature for one context is none for another, so one key can serve several uses. A longer one panics when signing, and `verifies` says no.
- `bytes()` of a private key gives the 32 bytes to keep. `from` also takes the long form that other programs keep, and looks whether it fits itself.
- How long signing takes differs from message to message, since most attempts are thrown away. The standard has it that way: how many there are is as likely for every key. With `sign_deterministic` the same message takes as long each time.

SLH-DSA rests on its hash alone, so it is the one to take for what has to hold for decades, such as the root of an update. Its keys are small and its signatures large. A `slhdsa.Kind` says which of the twelve it is:

| Kinds | Public key | Signature |
|---|---|---|
| `Sha128s`, `Shake128s` | 32 bytes | 7856 bytes |
| `Sha128f`, `Shake128f` | 32 | 17088 |
| `Sha192s`, `Shake192s` | 48 | 16224 |
| `Sha192f`, `Shake192f` | 48 | 35664 |
| `Sha256s`, `Shake256s` | 64 | 29792 |
| `Sha256f`, `Shake256f` | 64 | 49856 |

- Those with `f` sign some ten times faster, in about a tenth of a second. Those with `s` take about a second or more, and have the smaller signatures. Verifying is fast with all of them.
- `slhdsa.PrivateKey.random(kind, &sys.random)`, and `from(kind, &bytes)` for each of the three types. The bytes do not say of which kind they are, so keep it beside them.
- `sign`, `sign_deterministic` and `verifies` are those of ML-DSA.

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
| `select_bytes(&choice, &a, &b)` | the same for two `List(u8)` of one length. Two lengths panic |
| `select_item(&table, index)` | the item with a secret number. It reads the whole table, and gives 0 when there is none |
| `wipe(&var n)`, `wipe_bytes(&var bytes)` | writes zeros that the compiler does not leave out |

`wipe` reaches the value that it is given, and no copy. Registers, the stack, and the old memory of a list that grew keep theirs. What `std.crypto` makes of a secret in memory of its own is wiped before that is free again. The suite looks for it in all that a program has but its stack.

## Secrets and time
What runs, and where it reads and writes, does not depend on a key, a secret or the bytes that are hashed. It does depend on how many bytes there are, and on whether a message was genuine, which `open` says. These are the exceptions, and none of them tells of the key: the matrix of ML-KEM and ML-DSA, whose seed is a part of the public key; how many attempts a signature of ML-DSA takes, and the hints and challenge in it; and which random bytes ML-DSA leaves out when it makes a key. SLH-DSA is not looked at: its secrets go nowhere but into SHA-2 and SHA-3, which are, and what else decides is in the signature. `verifies` works with what everybody knows, and is left out. The suite looks at that: it runs each function with several secrets under valgrind, compares every instruction and every address, and refuses a division on the way.

That holds for the functions here, on Linux, on x86-64 and ARM, for the secrets that were tried. The programs for macOS and Windows are made by the same compiler and are not looked at. **Nobody looks at your program**: a secret that it compares with `==` as a list, branches on or uses as an index shows in its time.

## What is not here
MD5, SHA-1, RSA and TLS. The first two are broken, and a format that still asks for SHA-1, as websockets do, needs a package.
