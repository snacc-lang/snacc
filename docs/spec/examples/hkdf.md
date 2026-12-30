# std.crypto.hkdf

```test
use std.crypto.hkdf
use std.crypto.sha2

test "two keys out of one secret" {
    secret := "what both sides know".bytes()
    here := hkdf.of(sha2.Sha512.new, &secret, &[], &"from here".bytes(), 32)
    there := hkdf.of(sha2.Sha512.new, &secret, &[], &"from there".bytes(), 32)
    here.len() == 32 and here != there
}
test "in two halves" {
    secret := "what both sides know".bytes()
    key := hkdf.extract(sha2.Sha512.new, &secret, &"salt".bytes()).bytes.list()
    hkdf.expand(sha2.Sha512.new, &key, &"mail".bytes(), 100)
        == hkdf.of(sha2.Sha512.new, &secret, &"salt".bytes(), &"mail".bytes(), 100)
}
```
