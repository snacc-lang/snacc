# The other curves
**Take [`ed25519` and `x25519`](crypto.md) when the choice is yours.** They are faster, and less can go wrong with them. These are for what others ask for: certificates, TLS, hardware keys, Bitcoin.

| Module | What it is |
|---|---|
| `std.crypto.x448`, `std.crypto.ed448` | X25519 and Ed25519 on a larger curve, RFC 7748 and RFC 8032 |
| `std.crypto.ecdh` | Agreement on a secret on P-256, P-384 and P-521 |
| `std.crypto.ecdsa` | Signatures on the same curves, with SHA-256, SHA-384 and SHA-512 |
| `std.crypto.secp256k1` | ECDSA on secp256k1 with SHA-256 |
| `std.crypto.schnorr` | Schnorr signatures on secp256k1, BIP 340 |

The types of `ecdh` and `ecdsa` carry the size of the curve, as `ecdsa.PrivateKey256`, `ecdh.PublicKey384` or `ecdsa.Signature521`. A key or a signature of one curve does not fit another, and a key for `ecdh` does not sign.

## X448 and Ed448
They have the functions of [`x25519` and `ed25519`](crypto.md), and the same rules: `shared` gives `None` for a public key of low order, `ed448.PublicKey.from` refuses one, and a signature is always the same for the same message. Keys of X448 have 56 bytes, those of Ed448 have 57, and a signature has 114. It is the one without a context, and `Ed448ph` is not here.

They stand for 224 bits of strength, where the others have 128. **That is no reason to take them**: nobody breaks 128 bits, and a quantum computer breaks both.

## Keys of the others
`random(&sys.random)`, `from(&bytes)`, `bytes()` and `public()` are those of the other keys. A private key is a number with its high byte first, of 32, 48 or 66 bytes, and `from` gives `None` for 0 and for one that is too large. Those of `ecdh`, `ecdsa` and `secp256k1` also come [from files](crypto.md#keys-in-files).

`PublicKey256.from` takes both forms of SEC 1: x and y behind a 4, or x alone behind a 2 or a 3. It gives `None` for what is no point of the curve. `bytes()` gives the long form and `short()` the other. A key of `schnorr` is x alone, 32 bytes.

## Agreement
`key.shared(&public)` gives the x of the common point as a `Key` of 32, 48 or 66 bytes. As with X25519 it is no key yet, so give it to `hkdf`, and it does not say who the other side is. There is no `None`: every point that `from` lets through is a good one.

## Signatures
| | |
|---|---|
| `key.sign(&message, &sys.random)` | another signature each time |
| `key.sign_deterministic(&message)` | the same one each time, by RFC 6979. Prefer the first: a fault in the computer while it signs can give the key away with this one |
| `public.verifies(&message, &signature)` | whether that key signed exactly this message |
| `signature.der()`, `Signature256.from_der(&bytes)` | the form of certificates and TLS. `None` for what is written in any other way than the shortest |
| `signature.bytes()`, `Signature256.from(&bytes)` | the plain form, both numbers one behind the other, as JWT has it |

- **The random bytes are a help and no need.** The number that must never come twice is made of the key, the message and these bytes. With a bad source it is as good as `sign_deterministic`.
- **Whoever has a signature of `ecdsa` can make a second one** for the same message, without the key. So do not use a signature as the name of something. With `secp256k1` and `schnorr` there is only one form.
- The message is hashed here. There is no function for a hash that is already there, such as Ethereum's Keccak.
