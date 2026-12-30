# std.crypto.sha2

```test
use std.crypto.sha2

test "SHA-256" {
    digest := sha2.sha256(&"abc".bytes())
    digest.str()
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    sha2.Digest.parse(&digest.str()) == Some(digest)
    sha2.Digest.from(&digest.bytes.list()) == Some(digest)
    mut hasher := sha2.Sha256.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.finish() == digest
}
test "SHA-384" {
    digest := sha2.sha384(&"abc".bytes())
    digest.str()
        == "cb00753f45a35e8bb5a03d699ac65007272c32ab0eded1631a8b605a43ff5bed8086072ba1e7cc2358baeca134c825a7"
    sha2.Digest.parse(&digest.str()) == Some(digest)
    mut hasher := sha2.Sha384.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.finish() == digest
}
test "SHA-512" {
    digest := sha2.sha512(&"abc".bytes())
    digest.str()
        == "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f"
    sha2.Digest.parse(&digest.str()) == Some(digest)
    mut hasher := sha2.Sha512.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.finish() == digest
}
```
