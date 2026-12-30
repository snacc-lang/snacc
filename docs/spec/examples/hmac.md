# std.crypto.hmac

```test
use std.crypto.hmac
use std.crypto.sha2

test "authenticated with a key" {
    message := "pay 5".bytes()
    code := hmac.of(sha2.Sha256.new, &"key".bytes(), &message)
    code.str() == "54d4e3edd30d25138adefd6b6f6f474fc5022fde1dd424c14820aa5ec82b0770"
    code == hmac.of(sha2.Sha256.new, &"key".bytes(), &message)
    code != hmac.of(sha2.Sha256.new, &"other".bytes(), &message)
}
test "in pieces" {
    var hasher := hmac.Hasher.new(sha2.Sha512.new, &"key".bytes())
    hasher.push!(&"pay ".bytes())
    hasher.push!(&"5".bytes())
    other := hasher.again()
    other.finish() == hasher.finish()
    hasher.finish() == hmac.of(sha2.Sha512.new, &"key".bytes(), &"pay 5".bytes())
}
```
