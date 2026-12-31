# HMAC and HKDF

`hmac.of(sha2.Sha256.new, &key, &bytes)` is the `Digest` that only who has the key can make. The first argument says which hash. `hmac.Hasher.new(sha2.Sha256.new, &key)` is the same for pieces. Any type that fits `hmac.Hash` can be given, here and in `hkdf`, also a hash of your own: its `block()` is how many bytes it takes at once, and its `finish()` gives `hmac.Digest.of(bytes)`, from an `Array(u8, size)`. `hasher.again()` is one more with the same key and all that came so far.

Compare two of them as digests, with `==`. Two strings or lists stop at the first difference, and that tells an attacker how far a guess was right.

## std.crypto.hmac

```test
use std.crypto.hmac
use std.crypto.sha2

// SHA-256 twice, as Bitcoin has it.
Twice := (sum: sha2.Sha256) {
    new := () -> Twice { Twice(sha2.Sha256.new()) }
    push! := (&mut self, bytes: &List(u8)) { self.sum.push!(bytes) }
    finish := (&self) -> hmac.Digest(32) {
        hmac.Digest.of(Array.from(&sha2.sha256(&self.sum.finish().bytes()).bytes(), 0))
    }
    block := () -> int { sha2.Sha256.block() }
    wipe! := (&mut self) { self.sum.wipe!() }
}
test "with a hash of one's own" {
    key := List.repeat(u8(7), 64)
    code := hmac.of(Twice.new, &key, &"pay 5".bytes())
    mut inner := Twice.new()
    inner.push!(&List.repeat(bits.xor(u8(7), 0x36), 64))
    inner.push!(&"pay 5".bytes())
    mut outer := Twice.new()
    outer.push!(&List.repeat(bits.xor(u8(7), 0x5C), 64))
    outer.push!(&inner.finish().bytes())
    code == outer.finish()
}

test "authenticated with a key" {
    message := "pay 5".bytes()
    code := hmac.of(sha2.Sha256.new, &"key".bytes(), &message)
    code.str() == "54d4e3edd30d25138adefd6b6f6f474fc5022fde1dd424c14820aa5ec82b0770"
    code == hmac.of(sha2.Sha256.new, &"key".bytes(), &message)
    code != hmac.of(sha2.Sha256.new, &"other".bytes(), &message)
}
test "in pieces" {
    mut hasher := hmac.Hasher.new(sha2.Sha512.new, &"key".bytes())
    hasher.push!(&"pay ".bytes())
    hasher.push!(&"5".bytes())
    other := hasher.again()
    other.finish() == hasher.finish()
    hasher.finish() == hmac.of(sha2.Sha512.new, &"key".bytes(), &"pay 5".bytes())
}
```

## HKDF

`key: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &salt, &context)` makes a key out of what is secret and no good key, such as what two sides agreed on. The type says how long it is, 255 digests at most. Another `context` gives one that says nothing of the first, so one secret is enough for many keys. `salt` can be known to everybody, and empty.

`extract(hash, &secret, &salt)` and `expand(hash, &key, &context)` are its halves, for protocols that keep what is between them.

## std.crypto.hkdf

```test
use std.crypto.hkdf
use std.crypto.keys
use std.crypto.sha2

test "two keys out of one secret" {
    secret := "what both sides know".bytes()
    here: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &[], &"from here".bytes())
    there: keys.Key(32) = hkdf.of(sha2.Sha512.new, &secret, &[], &"from there".bytes())
    here != there
}
test "in two halves" {
    secret := "what both sides know".bytes()
    key := hkdf.extract(sha2.Sha512.new, &secret, &"salt".bytes())
    mail: keys.Key(100) = hkdf.expand(sha2.Sha512.new, key.reveal(), &"mail".bytes())
    mail == hkdf.of(sha2.Sha512.new, &secret, &"salt".bytes(), &"mail".bytes())
}
```
