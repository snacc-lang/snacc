# Sealed messages

Encrypt a message so that others can neither read it nor change it. **Take `chacha` with a random `XNonce` unless a protocol asks for something else.**

| | With `chacha.Nonce` | With `chacha.XNonce` |
|---|---|---|
| Algorithm | ChaCha20-Poly1305 | XChaCha20-Poly1305 |
| Nonce | 12 bytes, which you have to count | 24 bytes, which can be random |
| For | protocols that ask for it, and connections that count messages | everything else |

## std.crypto.chacha

`chacha.seal(&key, nonce, &message, &associated)` encrypts with a `Key(32)` and returns the message with 16 bytes after it. `chacha.open(&key, &nonce, &sealed, &associated)` returns the message.

- `open` returns `Err(chacha.Unauthentic)`, and no bytes, for anything changed or made with another input. Shorter than 16 bytes is `Err(chacha.TooShort)`.
- `associated` is data both sides already know, such as a number or a name. It is not encrypted, but has to match.
- **Two messages with one key and one nonce give away both.** So `seal` takes the nonce away: a second use does not compile. Count with `chacha.Nonce.number(n)`, or use `chacha.XNonce.random(&sys.random)`. `nonce.bytes()` travels with the message and is no secret: take it before `seal`.
- **If you count, use one key per direction and a new one after each start**, or a number repeats. `hkdf` makes them, with the direction in its context.
- Use a key with one of the two nonces, not both.
- ChaCha20 alone is not offered: without the tag a message can be changed bit by bit unnoticed.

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
    bytes := nonce.bytes()
    sealed := chacha.seal(&key, nonce, &"pay 5".bytes(), &header)
    sealed.len() == 5 + 16
    // The other side gets both.
    sent := chacha.XNonce.from(&bytes)?
    chacha.open(&key, &sent, &sealed, &header) == Ok("pay 5".bytes())
    chacha.open(&key, &sent, &sealed, &"to Bob".bytes()) == Err(chacha.Unauthentic)
}
test "sealed with a number" {
    key: keys.Key(32) = keys.Key.from(&List.repeat(u8(1), 32))?
    sealed := chacha.seal(&key, chacha.Nonce.number(1), &"one".bytes())
    chacha.open(&key, &chacha.Nonce.number(1), &sealed) == Ok("one".bytes())
    failed := chacha.open(&key, &chacha.Nonce.number(2), &sealed)
    failed == Err(chacha.Unauthentic)
    chacha.Unauthentic.str() == "the message is not authentic"
    chacha.open(&key, &chacha.Nonce.number(1), &sealed.slice(0, 9)) == Err(chacha.TooShort)
}
```

## std.crypto.gcm

AES-GCM, **for protocols that ask for AES**. `gcm.seal` and `gcm.open` are used like those of `chacha`, with the errors `gcm.Error`, which are the one of `chacha`.

- The key is a `Key(16)` or `Key(32)`; other sizes do not compile. The nonce is 12 bytes and the tag 16.
- You have to count `gcm.Nonce.number(n)`. **A repeated nonce lets others forge messages** for as long as the key is used.
- For many messages with one key, make `cipher := gcm.Cipher.new(&key)` once and call `cipher.seal(nonce, ..)` and `cipher.open(&nonce, ..)`.
- A message has at most 2^36 - 32 bytes. A longer one panics, and `open` finds it `Unauthentic`.
- Timing tells nothing about the key. The program asks the CPU for its AES instructions at run time, whatever `--level` it was built for. With them AES is about twice as fast as `chacha`, without them about six times slower.
- AES alone is not offered, nor 24-byte keys, other nonce lengths or shorter tags.

```test
use std.crypto.gcm
use std.crypto.keys
use std.lists
use std.strings

test "sealed with a number" {
    key: keys.Key(16) = keys.Key.from(&List.repeat(u8(1), 16))?
    nonce := gcm.Nonce.number(1)
    header := "to Ada".bytes()
    bytes := nonce.bytes()
    sealed := gcm.seal(&key, nonce, &"pay 5".bytes(), &header)
    sealed.len() == 5 + 16
    // The other side gets both, or counts too.
    sent := gcm.Nonce.from(&bytes)?
    gcm.open(&key, &sent, &sealed, &header) == Ok("pay 5".bytes())
    failed := gcm.open(&key, &sent, &sealed, &"to Bob".bytes())
    failed is Err(why) and why.str() == "the message is not authentic"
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
        once := () -> gcm.Nonce { gcm.Nonce.number(u64(i)) }
        sealed := cipher.seal(once(), &"pay 5".bytes())
        sealed == gcm.seal(&key, once(), &"pay 5".bytes())
        cipher.open(&once(), &sealed) == Ok("pay 5".bytes())
    }
}
```

## std.crypto.gcmsiv

AES-GCM-SIV survives a repeated nonce. `gcmsiv` is used like [`gcm`](#stdcryptogcm), with the same key and tag sizes and limits, its errors `gcmsiv.Error` and a `gcmsiv.Cipher`.

- A random nonce from `gcmsiv.Nonce.random(&sys.random)` works, and `number(n)` too.
- A repeated nonce only shows whether both messages were the same.
- It goes over each message twice.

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
    bytes := nonce.bytes()
    sealed := gcmsiv.seal(&key, nonce, &"pay 5".bytes(), &header)
    // The other side gets both.
    sent := gcmsiv.Nonce.from(&bytes)?
    gcmsiv.open(&key, &sent, &sealed, &header) == Ok("pay 5".bytes())
    failed := gcmsiv.open(&key, &sent, &sealed, &"to Bob".bytes())
    failed is Err(why) and why.str() == "the message is not authentic"
    gcmsiv.open(&key, &sent, &sealed.slice(0, 9)) == Err(gcmsiv.TooShort)
    // The same message with the same nonce is the same again.
    gcmsiv.seal(&key, sent, &"pay 5".bytes(), &header) == sealed
}
test "many messages with one key" {
    key: keys.Key(16) = keys.Key.from(&List.repeat(u8(1), 16))?
    // What AES makes of the key is made once.
    cipher := gcmsiv.Cipher.new(&key)
    cipher == gcmsiv.Cipher.new(&key)
    other: keys.Key(16) = keys.Key.from(&List.repeat(u8(2), 16))?
    cipher != gcmsiv.Cipher.new(&other)
    for i in 0..3 {
        once := () -> gcmsiv.Nonce { gcmsiv.Nonce.number(u64(i)) }
        sealed := cipher.seal(once(), &"pay 5".bytes())
        sealed == gcmsiv.seal(&key, once(), &"pay 5".bytes())
        cipher.open(&once(), &sealed) == Ok("pay 5".bytes())
    }
}
```
