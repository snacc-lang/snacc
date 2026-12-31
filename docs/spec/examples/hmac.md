# std.crypto.hmac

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
