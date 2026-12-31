# Sealed messages

| | With `chacha.Nonce` | With `chacha.XNonce` |
|---|---|---|
| Algorithm | ChaCha20-Poly1305 | XChaCha20-Poly1305 |
| Nonce | 12 bytes, which have to be counted | 24 bytes, which can be random |
| For | protocols that ask for it, and connections that count their messages | everything else |

`chacha.seal(&key, &nonce, &message, &associated)` gives the message, encrypted with a `Key(32)`, and 16 bytes behind it. `chacha.open(&key, &nonce, &sealed, &associated)` gives the message again, or `Err(chacha.Unauthentic)` for anything that was changed or made with something else, and then none of its bytes. What is shorter than 16 bytes is `Err(chacha.TooShort)`. `associated` is what both sides know anyway, such as a number or a name. It is not encrypted, but it has to be the same.

- **Two messages with one key and one nonce give away both.** `chacha.Nonce.number(n)` is for whoever counts, and `chacha.XNonce.random(&sys.random)` for whoever does not. `nonce.bytes()` goes along with the message and is no secret.
- **Whoever counts needs a key for each direction, and a new one after each start**, or the same number comes twice. `hkdf` makes them, with the direction in its context.
- Use a key with one of the two nonces, not with both.

## With AES
`gcm.seal` and `gcm.open`, `gcmsiv.seal` and `gcmsiv.open` are used in the same way, with the errors `gcm.Error` and `gcmsiv.Error`, which are the one of `chacha`. The key is a `Key(16)` or a `Key(32)`, and another size does not compile. The nonce has 12 bytes and the tag 16.

- **`gcm` is for protocols that ask for it.** Its `Nonce.number(n)` has to be counted: with one that comes twice others can make messages of their own, for as long as the key is used.
- `cipher := gcm.Cipher.new(&key)` is for many messages with one key. `cipher.seal(&nonce, ..)` and `cipher.open(&nonce, ..)` do the same, and what AES makes of the key is made once. `gcmsiv.Cipher` is used in the same way.
- `gcmsiv` has `Nonce.random(&sys.random)`, and `number(n)` too. When one comes twice, it shows whether both messages were the same, and nothing else. It goes over each message twice.
- A message has at most 2^36 - 32 bytes. A longer one panics, and `open` finds it `Unauthentic`.
- How long it takes tells nothing of the key. The program asks the CPU it runs on for its AES instructions, whatever `--level` it was built for, and with them both are about twice as fast as `chacha`. Without them they are some six times slower, and `chacha` is the one to take when nobody asks for AES.

AES alone is not offered, nor keys of 24 bytes, nonces of other lengths and shorter tags. ChaCha20 alone is not offered either: without the tag a message can be changed bit by bit, and nobody notices.

## std.crypto.chacha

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

## std.crypto.gcm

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

## std.crypto.gcmsiv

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
test "many messages with one key" {
    key: keys.Key(16) = keys.Key.from(&List.repeat(u8(1), 16))?
    // What AES makes of the key is made once.
    cipher := gcmsiv.Cipher.new(&key)
    cipher == gcmsiv.Cipher.new(&key)
    other: keys.Key(16) = keys.Key.from(&List.repeat(u8(2), 16))?
    cipher != gcmsiv.Cipher.new(&other)
    for i in 0..3 {
        nonce := gcmsiv.Nonce.number(u64(i))
        sealed := cipher.seal(&nonce, &"pay 5".bytes())
        sealed == gcmsiv.seal(&key, &nonce, &"pay 5".bytes())
        cipher.open(&nonce, &sealed) == Ok("pay 5".bytes())
    }
}
```
