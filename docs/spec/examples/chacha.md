# std.crypto.chacha

```test
use std.crypto.chacha
use std.lists
use std.testing

test "sealed with a random nonce" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := chacha.XKey.random(&source)
    nonce := chacha.XNonce.random(&source)
    sealed := key.seal(&nonce, &"pay 5".bytes(), "to Ada".bytes())
    sealed.len() == 5 + 16
    key.open(&nonce, &sealed, "to Ada".bytes()) == Ok("pay 5".bytes())
    key.open(&nonce, &sealed, "to Bob".bytes()) == Err(chacha.Unauthentic)
    // As the other side has them.
    key.str() == "XKey"
    again := chacha.XKey.from(&key.bytes())?
    sent := chacha.XNonce.from(&nonce.bytes())?
    again.open(&sent, &sealed, "to Ada".bytes()).ok()? == "pay 5".bytes()
}
test "sealed with a number" {
    key := chacha.Key.from(&List.repeat(u8(1), 32))?
    sealed := key.seal(&chacha.Nonce.number(1), &"one".bytes())
    key.open(&chacha.Nonce.number(1), &sealed) == Ok("one".bytes())
    failed := key.open(&chacha.Nonce.number(2), &sealed)
    failed == Err(chacha.Unauthentic)
    chacha.Unauthentic.str() == "the message is not authentic"
    key.open(&chacha.Nonce.number(1), &sealed.slice(0, 9)) == Err(chacha.TooShort)
}
```
