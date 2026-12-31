# std.crypto.rsa

Signatures of RSA, RFC 8017, for certificates and for keys that are already there. **For a new key take [`ed25519`](README.md)**: it signs about 25 times as fast, and its keys have 32 bytes.

| | |
|---|---|
| `PrivateKey.from_der(&bytes)` | PKCS #8 or PKCS #1, which PEM calls `PRIVATE KEY` and `RSA PRIVATE KEY` |
| `key.public()` | the other half |
| `key.sign(&message, hash, &sys.random)` | RSASSA-PSS, with a salt as long as the hash |
| `key.sign_pkcs1(&message, hash)` | PKCS #1 v1.5, for protocols that ask for it, such as `RS256` of JSON Web Tokens: the same signature each time. Panics for a key of `rsassaPss` |
| `signature.bytes()`, `Signature.from(&bytes)` | the bytes that are sent. `None` for fewer than 256 or more than 1024 |
| `PublicKey.from_der(&bytes)` | a SubjectPublicKeyInfo, which PEM calls `PUBLIC KEY` |
| `PublicKey.from(&modulus, exponent)` | the modulus with its high byte first, as in a JSON Web Key |
| `public.verifies(&message, &signature, hash)` | whether it is a signature with PSS and a salt as long as the hash |
| `public.verifies_pkcs1(&message, &signature, hash)` | the same for PKCS #1 v1.5, which most certificates still have |

`hash` is `rsa.Hash.Sha256`, `Sha384` or `Sha512`. PSS uses it for everything, the mask too.

- `from_der` gives `None` for a modulus below 2048 or above 8192 bits, an even exponent or one below 3 or above 32 bits, a key with more than two primes, primes whose lengths differ by too many bits, or primes that do not fit with what belongs to them. The private exponent itself is not looked at, since the primes have their own.
- A key of `rsassaPss`, `openssl genpkey -algorithm RSA-PSS`, is read too. It signs and verifies with PSS only, and with one hash when it names one: then `sign` with another one panics. One that asks for a salt longer than its hash, or for SHA-1, is `None`.
- `sign` checks what it made before it gives it away. A signature that went wrong on the way gives the primes away, so then it is a panic.
- A signature is `False` for whoever wrote its padding in any other way than the one right form.

## What is not here
**Encrypting.** PKCS #1 v1.5 has been broken again and again since 1998, and [`hpke`](hpke.md) is what to use instead of OAEP. There are also no new signatures with PKCS #1 v1.5, and no function that makes a key: `openssl genpkey -algorithm RSA` does.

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
}
test "what is no key" {
    rsa.PublicKey.from_der(&[0x30, 0]) is None
    // 1024 bits.
    rsa.PublicKey.from(&List.repeat(u8(255), 128), 0x10001) is None
    rsa.PublicKey.from(&List.repeat(u8(255), 256), 0x10001) is Some(_)
}
```
