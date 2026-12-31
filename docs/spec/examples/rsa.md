# std.crypto.rsa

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
