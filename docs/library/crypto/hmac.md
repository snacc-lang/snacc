# HMAC and HKDF

Use HMAC to check that a message comes from somebody who has the key, and HKDF to make keys from a secret.

## std.crypto.hmac

`hmac.of(sha2.Sha256.new, &key, &bytes)` returns an `hmac.Code` that only a holder of the key can make. The first argument picks the hash.

- **The key is a [`Secret`](secret.md) or a [`Key(n)`](keys.md)**, so it cannot change places with the message. An empty one is a panic, since everybody has that one: check a setting that can be missing.
- For data in pieces use `hmac.Hasher.new(sha2.Sha256.new, &key)`. `hasher.again()` copies it, with the key and all so far.
- **Compare two codes with `==`, and not their text or bytes.** `hmac.Code.parse(text)` reads one from hex, and `hmac.Code.from(&bytes)` one from bytes. Comparing strings or lists stops at the first difference, which tells an attacker how far a guess was right. [`snacc check`](../../tools/checks.md) finds that.
- `code.str()` is hex and `code.bytes()` a list, to send it.
- Any type that fits `hmac.Hash` works, here and in `hkdf`, also your own hash: `block()` is how many bytes it takes at once, and `finish()` returns `hmac.Digest.of(bytes)` from an `Array(u8, size)`.

```test
use std.crypto.hmac
use std.crypto.sha2
use std.secret.Secret
use std.strings

// SHA-256 twice, as Bitcoin has it.
Twice := (sum: sha2.Sha256) {
    new := () -> Twice { Twice(sha2.Sha256.new()) }
    push := (&mut self, bytes: &List(u8)) { self.sum.push(bytes) }
    finish := (&self) -> hmac.Digest(32) {
        hmac.Digest.of(Array.from(&sha2.sha256(&self.sum.finish().bytes()).bytes(), 0))
    }
    block := () -> int { sha2.Sha256.block() }
    wipe := (&mut self) { self.sum.wipe() }
}
test "with a hash of one's own" {
    sevens := Secret.from(List.repeat(u8(7), 64))
    code := hmac.of(Twice.new, &sevens, &"pay 5".bytes())
    mut inner := Twice.new()
    inner.push(&List.repeat(bits.xor(u8(7), 0x36), 64))
    inner.push(&"pay 5".bytes())
    mut outer := Twice.new()
    outer.push(&List.repeat(bits.xor(u8(7), 0x5C), 64))
    outer.push(&inner.finish().bytes())
    hmac.Code.from(&outer.finish().bytes()) == Some(code)
}

key := (text: &str) -> Secret(List(u8)) { Secret.from(text.bytes()) }
test "authenticated with a key" {
    message := "pay 5".bytes()
    code := hmac.of(sha2.Sha256.new, &key("key"), &message)
    code.str() == "54d4e3edd30d25138adefd6b6f6f474fc5022fde1dd424c14820aa5ec82b0770"
    code == hmac.of(sha2.Sha256.new, &key("key"), &message)
    code != hmac.of(sha2.Sha256.new, &key("other"), &message)
}
test "what a webhook sends" {
    header := "sha256=54d4e3edd30d25138adefd6b6f6f474fc5022fde1dd424c14820aa5ec82b0770"
    code := hmac.of(sha2.Sha256.new, &key("key"), &"pay 5".bytes())
    hmac.Code.parse(header.strip_prefix("sha256=")?) == Ok(code)
    hmac.Code.parse("54d4") != Ok(code)
}
test "in pieces" {
    mut hasher := hmac.Hasher.new(sha2.Sha512.new, &key("key"))
    hasher.push(&"pay ".bytes())
    hasher.push(&"5".bytes())
    other := hasher.again()
    other.finish() == hasher.finish()
    hasher.finish() == hmac.of(sha2.Sha512.new, &key("key"), &"pay 5".bytes())
}
```

## std.crypto.hkdf

`key: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &salt, &context)` turns a secret that is not yet a good key, such as what two sides agreed on, into one.

- The type sets the length, 255 digests at most.
- Another `context` gives an unrelated key, so one secret is enough for many keys.
- `secret` is a `Secret`, a `Key(n)` or the `Shared(n)` of a [key agreement](agreement.md).
- `salt` does not have to be secret, and can be empty.
- `extract(hash, &secret, &salt)` and `expand(hash, &key, &context)` are the two halves, for protocols that keep what is between them.

```test
use std.crypto.hkdf
use std.crypto.keys
use std.crypto.sha2
use std.secret.Secret

test "two keys out of one secret" {
    secret := Secret.from("what both sides know".bytes())
    here: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &[], &"from here".bytes())
    there: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &[], &"from there".bytes())
    here != there
}
test "in two halves" {
    secret := Secret.from("what both sides know".bytes())
    main := hkdf.extract(sha2.Sha512.new, &secret, &"salt".bytes())
    mail: keys.Key(100) = hkdf.expand(sha2.Sha512.new, &main, &"mail".bytes())
    mail == hkdf.of(sha2.Sha512.new, &secret, &"salt".bytes(), &"mail".bytes())
}
```
