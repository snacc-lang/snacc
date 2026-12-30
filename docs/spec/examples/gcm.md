# std.crypto.gcm

```test
use std.crypto.gcm
use std.crypto.keys
use std.lists
use std.strings

test "sealed with a number" {
    key: keys.Key(16) = keys.Key.from(&List.repeat(u8(1), 16))?
    nonce := gcm.Nonce.number(1)
    header := "to Ada".bytes()
    sealed := gcm.seal(&key, &nonce, &"pay 5".bytes(), &header)
    sealed.len() == 5 + 16
    gcm.open(&key, &nonce, &sealed, &header) == Ok("pay 5".bytes())
    failed := gcm.open(&key, &nonce, &sealed, &"to Bob".bytes())
    failed is Err(why) and why.str() == "the message is not authentic"
    // As the other side has it.
    sent := gcm.Nonce.from(&nonce.bytes())?
    gcm.open(&key, &sent, &sealed.slice(0, 9)) == Err(gcm.TooShort)
}
test "many messages with one key" {
    key: keys.Key(16) = keys.Key.from(&List.repeat(u8(1), 16))?
    // What AES makes of the key is made once.
    cipher := gcm.Cipher.new(&key)
    cipher == gcm.Cipher.new(&key)
    other: keys.Key(16) = keys.Key.from(&List.repeat(u8(2), 16))?
    cipher != gcm.Cipher.new(&other)
    for i in 0..3 {
        nonce := gcm.Nonce.number(u64(i))
        sealed := cipher.seal(&nonce, &"pay 5".bytes())
        sealed == gcm.seal(&key, &nonce, &"pay 5".bytes())
        cipher.open(&nonce, &sealed) == Ok("pay 5".bytes())
    }
}
```
