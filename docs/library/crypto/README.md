# Cryptography

Keys, sealed messages, agreement and signatures. Hashes, and what is made of them, are on [a page of their own](hashes.md). Everything is ordinary snacc, held against the vectors of NIST, of Wycheproof and of the authors.

**Nobody outside of this project has audited it.** The tests find wrong results and most ways in which time shows a secret. They do not replace somebody who looks for mistakes for a living. If a break would cost you much, take a library that was audited.

| Module | Is |
|---|---|
| `std.crypto.sha2` | SHA-256, SHA-384 and SHA-512, FIPS 180-4 |
| `std.crypto.sha3` | SHA3-256, SHA3-512, SHAKE128 and SHAKE256, FIPS 202 |
| `std.crypto.blake2` | BLAKE2b, RFC 7693: a hash of 1 to 64 bytes, with a key too |
| `std.crypto.blake3` | BLAKE3: a hash that is fast for much data, with a key too |
| `std.crypto.hmac` | HMAC, RFC 2104: whether a message comes from who has the key |
| `std.crypto.hkdf` | HKDF, RFC 5869: keys out of one secret |
| `std.crypto.argon2` | Argon2id, RFC 9106: for passwords |
| `std.crypto.keys` | secret bytes that are wiped when nobody has them any more |
| `std.crypto.chacha` | ChaCha20-Poly1305, RFC 8439, and XChaCha20-Poly1305: messages that others can neither read nor change |
| `std.crypto.gcm` | AES-GCM, NIST SP 800-38D: the same, where a protocol asks for AES |
| `std.crypto.gcmsiv` | AES-GCM-SIV, RFC 8452: the same, and a nonce that comes twice does little harm |
| `std.crypto.x25519` | X25519, RFC 7748: two sides agree on a secret |
| `std.crypto.ed25519` | Ed25519, RFC 8032: signatures |
| `std.crypto.mlkem` | ML-KEM, FIPS 203: a secret for the holder of a key, safe from quantum computers too |
| `std.crypto.xwing` | X-Wing, version 11 of the draft: ML-KEM-768 and X25519 in one |
| `std.crypto.mldsa` | ML-DSA, FIPS 204: signatures, safe from quantum computers too |
| `std.crypto.slhdsa` | SLH-DSA, FIPS 205: signatures that need nothing but a good hash |
| `std.crypto.constant` | comparing, choosing and wiping without a trace of the numbers |

## Secrets and time
What runs, and where it reads and writes, does not depend on a key, a secret or the bytes that are hashed. It does depend on how many bytes there are, on whether a message was genuine, which `open` says, and on whether bytes are a key at all. These are the exceptions. None of them reveals the key: the matrix of ML-KEM and ML-DSA, whose seed is part of the public key; how many attempts an ML-DSA signature takes, and the hints and challenge in it; and which random bytes ML-DSA leaves out when it makes a key. SLH-DSA is not looked at: its secrets go nowhere but into SHA-2 and SHA-3, which are, and what else decides is in the signature. `verifies` works with what everybody knows, and is left out. The suite looks at that: it runs each function with several secrets under valgrind, compares every instruction and every address, and refuses a division on the way.

That holds for the functions here, on Linux, on x86-64 and ARM, for the secrets that were tried. The programs for macOS and Windows are made by the same compiler and are not looked at. **Nobody looks at your program**: a secret that it compares with `==` as a list, branches on or uses as an index shows in its time.

## What is not here
MD5, which is broken. SHA-1 is broken too and only there for [old protocols](hashes.md). P-256 and its like are in [curves](curves.md), RSA is in [rsa](rsa.md), and TLS is in [tls](../network/tls.md).
