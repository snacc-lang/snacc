# std.crypto.ristretto255
A group of a prime order made of Curve25519, RFC 9496. **It is for whoever builds a protocol** out of its rules, such as an OPRF, a login by password or a signature of several people. To sign take `ed25519`, to agree on a key `x25519`, and to encrypt to somebody [`hpke`](hpke.md).

## Numbers
A `Scalar` is a number modulo the order of the group. It is a secret unless the protocol says otherwise: it is wiped, compared in constant time, and `str` does not show it. What `reveal()` gives is a secret too.

| | |
|---|---|
| `Scalar.random(&sys.random)` | any of them |
| `Scalar.hashed(&message, &domain)` | from a message, as RFC 9497 has it |
| `Scalar.derived(&bytes)` | from 64 bytes that are random or a hash |
| `Scalar.from(&bytes)`, `reveal()` | the 32 bytes, the low one first. `None` for a number that is not below the order |
| `a + b`, `a - b`, `a * b` | |
| `a.inverse()` | 1 divided by it, `None` for 0 |

## Elements
| | |
|---|---|
| `Element.base(&scalar)` | the generator, so many times |
| `Element.hashed(&message, &domain)` | from a message, by RFC 9380. Nobody knows how many times the generator it is |
| `Element.derived(&bytes)` | the same from 64 bytes that are random or a hash |
| `Element.neutral()` | what changes nothing when it is added |
| `Element.from(&bytes)`, `bytes()` | the 32 bytes. Each element has only these, and `None` is for all others |
| `a + b`, `a - b`, `-a`, `a * scalar`, `a == b` | in constant time |

An element can be a secret, so its hash is the same for all. A table of public ones takes `bytes()` as keys.

- **`Element.from` takes the neutral element**, 32 zeros. Most protocols have to refuse it when it comes from somebody else, so compare with `Element.neutral()`.
- `domain` names the protocol, its version and what the result is for, as `"example-v1-login".bytes()`. It has 1 to 255 bytes, and any other length is a panic.
