# std.crypto.chacha

```test
use std.crypto.chacha
use std.crypto.keys
use std.lists
use std.testing

test "sealed with a random nonce" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key: keys.Key(32) = keys.Key.random(&source)
    nonce := chacha.XNonce.random(&source)
    header := "to Ada".bytes()
    sealed := chacha.seal(&key, &nonce, &"pay 5".bytes(), &header)
    sealed.len() == 5 + 16
    chacha.open(&key, &nonce, &sealed, &header) == Ok("pay 5".bytes())
    chacha.open(&key, &nonce, &sealed, &"to Bob".bytes()) == Err(chacha.Unauthentic)
    // As the other side has it.
    sent := chacha.XNonce.from(&nonce.bytes())?
    chacha.open(&key, &sent, &sealed, &header).ok()? == "pay 5".bytes()
}
test "sealed with a number" {
    key: keys.Key(32) = keys.Key.from(&List.repeat(u8(1), 32))?
    sealed := chacha.seal(&key, &chacha.Nonce.number(1), &"one".bytes())
    chacha.open(&key, &chacha.Nonce.number(1), &sealed) == Ok("one".bytes())
    failed := chacha.open(&key, &chacha.Nonce.number(2), &sealed)
    failed == Err(chacha.Unauthentic)
    chacha.Unauthentic.str() == "the message is not authentic"
    chacha.open(&key, &chacha.Nonce.number(1), &sealed.slice(0, 9)) == Err(chacha.TooShort)
}
```
