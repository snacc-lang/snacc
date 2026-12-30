# std.crypto.gcmsiv

```test
use std.crypto.gcmsiv
use std.crypto.keys
use std.lists
use std.strings
use std.testing

test "sealed with a random nonce" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key: keys.Key(32) = keys.Key.random(&source)
    nonce := gcmsiv.Nonce.random(&source)
    header := "to Ada".bytes()
    sealed := gcmsiv.seal(&key, &nonce, &"pay 5".bytes(), &header)
    gcmsiv.open(&key, &nonce, &sealed, &header) == Ok("pay 5".bytes())
    failed := gcmsiv.open(&key, &nonce, &sealed, &"to Bob".bytes())
    failed is Err(why) and why.str() == "the message is not authentic"
    // As the other side has it.
    sent := gcmsiv.Nonce.from(&nonce.bytes())?
    gcmsiv.open(&key, &sent, &sealed.slice(0, 9)) == Err(gcmsiv.TooShort)
    // The same message with the same nonce is the same again.
    gcmsiv.seal(&key, &nonce, &"pay 5".bytes(), &header) == sealed
}
```
