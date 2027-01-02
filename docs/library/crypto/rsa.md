# std.crypto.rsa

RSA signatures (RFC 8017), for certificates and keys that already exist. **For a new key take [`ed25519`](signatures.md)**: it signs about 25 times as fast, and its keys are 32 bytes.

| Function | Does |
|---|---|
| `PrivateKey.from_der`, `.from_pem`, `key.der()`, `.pem()` | [as for every key](keys.md#keys-in-files) |
| `key.public()` | the public key |
| `key.sign(&message, hash, &sys.random)` | RSASSA-PSS, with a salt as long as the hash |
| `key.sign_pkcs1(&message, hash)` | PKCS #1 v1.5, for protocols that ask for it, such as `RS256` of JSON Web Tokens. The same signature each time |
| `signature.bytes()`, `Signature.from(&bytes)` | the bytes that are sent. `None` for fewer than 128 or more than 1024 |
| `PublicKey.from_der`, `.from_pem`, `public.der()`, `.pem()` | [as for every key](keys.md#keys-in-files) |
| `PublicKey.from(&modulus, exponent)` | from a big-endian modulus, as in a JSON Web Key |
| `public.parts()` | both again, as `(modulus, exponent)` |
| `WeakKey.from_der`, `.from_pem`, `.from` | [a public key from 1024 bits on](#weak-keys), which only checks |
| `public.verifies(&message, &signature, hash)` | checks a PSS signature with a salt as long as the hash |
| `public.verifies_pkcs1(&message, &signature, hash)` | checks PKCS #1 v1.5, which most certificates still use |

`hash` is `rsa.Hash.Sha256`, `Sha384` or `Sha512`. PSS uses it for everything, the mask too.

## Keys that are refused

`from_der` returns `Err(keys.Unreadable)` for:

- a modulus below 2048 or above 8192 bits
- an exponent that is even, below 3 or above 32 bits
- a key from the chips of Infineon that ROCA broke (CVE-2017-15361), whatever its length. A `WeakKey` is not one either
- more than two primes, primes whose lengths differ by too many bits, or primes that do not fit the rest of the key

The private exponent itself is not checked, since the primes have their own.

## Weak keys

Some protocols still ask to check what a shorter key signed, such as DKIM for mail (RFC 8301). `rsa.WeakKey` is a public key of 1024 to 8192 bits with `verifies`, `verifies_pkcs1` and `bits()`, and nothing else. It is a type of its own, so each place that accepts such keys says so, and a function that takes a `PublicKey` never gets one. There is no weak key that signs.

**Who can pay for the computing breaks 1024 bits and signs as somebody else.** Take a `WeakKey` only where the protocol says so, and treat "right" as a hint.

## PSS keys and safety

- `rsassaPss` keys (`openssl genpkey -algorithm RSA-PSS`) are read too. They sign and verify with PSS only, so `sign_pkcs1` panics. If the key names a hash, `sign` with another one panics. A key that asks for a salt longer than its hash, or for SHA-1, is `None`.
- `sign` checks its result before returning it, and panics if it is wrong, since a faulty signature reveals the primes.
- A signature with padding in any other form than the right one is `False`.

## What is not here

**Encryption.** PKCS #1 v1.5 encryption has been broken again and again since 1998, and [`hpke`](hpke.md) is what to use instead of OAEP. There is also no function that makes a key: use `openssl genpkey -algorithm RSA`.

## Example

```test
use std.encoding.base64
use std.crypto.rsa
use std.lists
use std.strings
use std.testing

// What stands between `BEGIN RSA PRIVATE KEY` and its end.
pem := "MIIEogIBAAKCAQEA3MQt/fVxL59kOx/4eTHmlMyTGcEHEqYTKalj4ny8PVaIJ/0g+1BvRneiXaEWLGmoaqutTeEW6gUEdbZhvH70pzo4lV/w6mzSRbf797SUbtjdOUu/HTFOK2L5Tswnabr0o+96HMVr08CXkZxqiKYB/WfZX4VDN79ZZWa88GK7DwprhuB1mD6bFZaNXjTphU49apX1Zqx1HiY3ft+rG+WStctLRlfnbI1CXEqClLqz1ONgTvlPIRTwJWeGM4yXvveOWbJtqI3rFByCB9cAwN8qHUp3bfX6EWbriUoXUM6XYg1gWZmGSPxXkSMWjA+thB7RQ9K0AdRhE+9JaOGUgDa/1QIDAQABAoIBAArBJCQX5xKPafdRtyMWSc82s7V14wrm8WOJQi79bcEc3EdQbDZ57wsd1wMceWNNUVxC7o9u7JTBYlEmrZZcZpLX7KY639ZXr0WgsRhadmmmTF6XFfa4LmtBfXd3zWANRg96DMw713p1CnKC42iykkG+jkcPi5xQCMI+Z0FcRJRhUcVWcWregyyuTUiZFtzlp9Q8zWW0Bclhr6HUeF+k8Sbmu9Q0d+Nnmde6bE0Ncy8RDrHajqZ3qtIDR/KuKysHUdNjIFErDAypnBlvOANtiA30h438ywnOF5U83oDXb3hqO5RUe8WXl7yWwExteB0LyKgpCoui3lrpURshgLl15JECgYEA/jMbchNV5/G0kYMO3SEdnsyxy6g0CI7I0/NmAjv4Qi3v9DyvMnR3ifyPkVJS9BZpRnlmgjT9lv88pk5dw0w8UYenGo1zGGcEPtR83hukNPkuSJuYiPnZQvpkkssaMnjQ54/ZzavMb6ma6BxvEvbQMMyrDP+bpOCe3PLumAGO0MUCgYEA3lR0PU0sDWhBpfwrLT+kzCToMei/heLp+Ty2DoOziywnRVkqilVxLCEVcymUu/54/1i+dGUjwrneTN096r57NR6SdiS+ocJkMpJkwejUfq5PcpWHjqw20cfaNlFICcBzvYklwZNNPasuAhDJP3rMk2m6WWhwUWkZMAZcoSA8A9ECgYBbxT+nU2u0LQKvdc0r8ASti+C0UalXXZULT9gH/naGDeePGUl2wa1WV6PNJxdjn6OqGbH0WAUlOkg/EhOvqhospPijEWX37VkPBc9+sCP8K+mVtPbAnNLe517f0AtJJWzl7H0JT3ii52xRV9KR2iEXPQyTyMP8Jku0INAaeJWCsQKBgGpj3Y/sGvV7e1azefHYL8MkshwX9XZbJH2JCNGfQk6J3Wz5AztZMaPdXQdT0YG4fywpylGmiFtJWFBN2rA3YHwF2i5A3RxJCmuM1Dxabz0Dqq75UPn7/OucCBbQBHnuJzR+qZudImwtOwHwCG2hFL5B7NOV/5FlipEJqk/MPgvRAoGALbLsrrlsoaUDIKp/+wOn2oPZD7jMtIF1T/0Bgmf2d10+hke8rxFi/iqhLBYugnd6kN8tyG0zTyAqIHZ3QGtFMgtRNdtQmVqAKdSH+qY7ZeL196aaXEtzNX+/Mr53TATPb/ePQrSv3by1DxxOi/tA3n82f8wTjTR7bFJb8iZ1BzI="

test "a signature with PSS" {
    key := rsa.PrivateKey.from_der(&base64.parse(pem)?)?
    message := "hello".bytes()
    // `sys.random` in a program.
    signature := key.sign(&message, rsa.Hash.Sha256, &testing.entropy(1))
    public := key.public()
    signature.bytes().len() == 256 and public.verifies(&message, &signature, rsa.Hash.Sha256)
    not public.verifies(&"other".bytes(), &signature, rsa.Hash.Sha256)
    // Another hash, and another padding.
    not public.verifies(&message, &signature, rsa.Hash.Sha384)
    not public.verifies_pkcs1(&message, &signature, rsa.Hash.Sha256)
    key.str() == "PrivateKey"
    old := key.sign_pkcs1(&message, rsa.Hash.Sha256)
    public.verifies_pkcs1(&message, &old, rsa.Hash.Sha256)
    rsa.PublicKey.from_pem(&public.pem())?.der() == public.der()
    (modulus, exponent) := public.parts()
    rsa.PublicKey.from(&modulus, exponent)?.der() == public.der()
}
test "what is no key" {
    rsa.PublicKey.from_der(&[0x30, 0]) is Err(_)
    // 1024 bits, and one bit less.
    rsa.PublicKey.from(&List.repeat(u8(255), 128), 0x10001) is None
    rsa.WeakKey.from(&List.repeat(u8(255), 128), 0x10001)?.bits() == 1024
    rsa.WeakKey.from(&[127].concat(&List.repeat(u8(255), 127)), 0x10001) is None
    rsa.PublicKey.from(&List.repeat(u8(255), 256), 0x10001) is Some(_)
}
```
