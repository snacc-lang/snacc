# std.crypto.rsa
Signatures of RSA, RFC 8017, for certificates and for keys that are already there. **For a new key take [`ed25519`](crypto.md)**: it signs about 25 times as fast, and its keys have 32 bytes.

| | |
|---|---|
| `PrivateKey.from_der(&bytes)` | PKCS #8 or PKCS #1, which PEM calls `PRIVATE KEY` and `RSA PRIVATE KEY` |
| `key.public()` | the other half |
| `key.sign(&message, hash, &sys.random)` | RSASSA-PSS, with a salt as long as the hash |
| `signature.bytes()`, `Signature.from(&bytes)` | the bytes that are sent. `None` for fewer than 256 or more than 1024 |
| `PublicKey.from_der(&bytes)` | a SubjectPublicKeyInfo, which PEM calls `PUBLIC KEY` |
| `PublicKey.from(&modulus, exponent)` | the modulus with its high byte first, as in a JSON Web Key |
| `public.verifies(&message, &signature, hash)` | whether it is a signature with PSS and a salt as long as the hash |
| `public.verifies_pkcs1(&message, &signature, hash)` | the same for PKCS #1 v1.5, which most certificates still have |

`hash` is `rsa.Hash.Sha256`, `Sha384` or `Sha512`. PSS uses it for everything, the mask too.

- `from_der` gives `None` for a modulus below 2048 or above 8192 bits, an exponent that is even, below 3 or above 32 bits, a key of more than two primes, one whose primes differ by more than some bits in length, and one whose primes and what belongs to them do not fit. The private exponent itself is not looked at, since the primes have their own.
- `sign` checks what it made before it gives it away. A signature that went wrong on the way gives the primes away, so then it is a panic.
- A signature is `False` for whoever wrote its padding in any other way than the one right form.

## What is not here
**Encrypting.** PKCS #1 v1.5 has been broken again and again since 1998, and [`hpke`](hpke.md) is what to use instead of OAEP. There are also no new signatures with PKCS #1 v1.5, and no function that makes a key: `openssl genpkey -algorithm RSA` does.
