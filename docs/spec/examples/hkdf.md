# std.crypto.hkdf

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
