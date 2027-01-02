# Cryptography

Keys, hashes, sealed messages, key agreement and signatures, all in ordinary snacc, tested against the vectors of NIST, Wycheproof and the authors.

## Which one do I take

| You want to | Take |
|---|---|
| encrypt with a key both sides have | [`chacha`](sealed.md) with a random `XNonce` |
| encrypt to the holder of a public key | [`hpke`](hpke.md) with `xwing` |
| sign | [`ed25519`](signatures.md) |
| agree on a key | [`x25519`](agreement.md), or [`xwing`](encapsulation.md) against quantum computers |
| hash | [`sha2`](hashes.md) where others read it, [`blake3`](blake.md) for large data of your own |
| store passwords | [`argon2`](passwords.md) |
| check that a message is from the key holder | [`hmac`](hmac.md) |
| make several keys from one secret | [`hkdf`](hmac.md#stdcryptohkdf) |
| talk over the network | [`tls`](../network/tls.md) |

**Nobody outside of this project has audited it.** The tests find wrong results and most ways in which timing leaks a secret. They do not replace a professional review. If a break would cost you much, use an audited library.

## All modules

| Module | Is |
|---|---|
| `std.crypto.sha2` | SHA-256, SHA-384 and SHA-512, FIPS 180-4 |
| `std.crypto.sha3` | SHA3-256, SHA3-512, SHAKE128 and SHAKE256, FIPS 202 |
| `std.crypto.blake2` | [BLAKE2b](blake.md), RFC 7693: a hash of 1 to 64 bytes, optionally with a key |
| `std.crypto.blake3` | [BLAKE3](blake.md): a fast hash for much data, optionally with a key |
| `std.crypto.hmac` | HMAC, RFC 2104: authenticates a message with a key |
| `std.crypto.hkdf` | HKDF, RFC 5869: keys from one secret |
| `std.crypto.argon2` | Argon2id, RFC 9106: for passwords |
| `std.crypto.keys` | [secret bytes](keys.md) that are wiped when dropped |
| `std.crypto.chacha` | ChaCha20-Poly1305 (RFC 8439) and XChaCha20-Poly1305 |
| `std.crypto.gcm` | AES-GCM (NIST SP 800-38D), where a protocol asks for AES |
| `std.crypto.gcmsiv` | AES-GCM-SIV (RFC 8452): a repeated nonce does little harm |
| `std.crypto.x25519` | X25519, RFC 7748 |
| `std.crypto.ed25519` | Ed25519, RFC 8032 |
| `std.crypto.mlkem` | ML-KEM, FIPS 203: quantum-safe key encapsulation |
| `std.crypto.xwing` | X-Wing (draft version 11): ML-KEM-768 and X25519 in one |
| `std.crypto.mldsa` | ML-DSA, FIPS 204: quantum-safe signatures |
| `std.crypto.slhdsa` | SLH-DSA, FIPS 205: signatures that only need a good hash |
| `std.crypto.constant` | [comparing, choosing and wiping](constant.md) without leaking through timing |
| `std.crypto.sha1` | SHA-1, broken, [only for old protocols](hashes.md#stdcryptosha1) |
| `std.crypto.x448`, `std.crypto.ed448` | [X448 and Ed448](curve448.md), RFC 7748 and RFC 8032 |
| `std.crypto.ecdh`, `std.crypto.ecdsa` | [P-256, P-384 and P-521](curves.md) |
| `std.crypto.rsa` | [RSA signatures](rsa.md), RFC 8017 |
| `std.crypto.hpke` | [encrypting to a public key](hpke.md), RFC 9180 |
| `std.crypto.tls` | [TLS](../network/tls.md), RFC 9846 |
| `std.crypto.refusals` | [why a file is not the key](keys.md#keys-in-files), for packages with keys of their own |
| `std.crypto.x509`, `std.crypto.pem` | [certificates and PEM](../network/x509.md) |

Also here: [`std.secret`](secret.md) to keep secrets out of logs.

## Secrets and time

What runs, and which memory it reads and writes, does not depend on a key, a secret or the hashed bytes. It does depend on:

- how many bytes there are
- whether a message was genuine, which `open` tells you
- whether bytes are a key at all

There are further exceptions, none of which reveals the key:

- the matrix of ML-KEM and ML-DSA, whose seed is part of the public key
- the number of attempts an ML-DSA signature takes, and its hints and challenge
- which random bytes ML-DSA discards when it makes a key

The test suite runs [`snacc test --secrets`](../../tools/secrets.md) over each function. Signing with SLH-DSA takes too long for that as a whole. Checked are a new key and the signature of one small tree of each kind, at a fixed place. Which place it is comes from the message and is in the signature. `verifies` works on public data and is left out.

On ARM a thread that handles a secret asks the CPU to take the same time for any numbers (`PSTATE.DIT`), if it has that. On x86 only the kernel could ask.

This holds for these functions, on Linux, on x86-64 and ARM, for the secrets tried. The programs for macOS and Windows come from the same compiler and are not checked. A program that compares a secret list with `==`, branches on a secret or uses it as an index shows it in its timing: [check yours the same way](../../tools/secrets.md).

## What is not here

MD5, which is broken.
