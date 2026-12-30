# std.crypto.sha3

```test
use std.crypto.sha3
use std.encoding.hex

test "SHA3-256" {
    digest := sha3.sha256(&"abc".bytes())
    digest.str()
        == "3a985da74fe225b2045c172d6bd390bd855f086e3e9d525b46bfe24511431532"
    sha3.Digest.parse(&digest.str()) == Some(digest)
    mut hasher := sha3.Sha256.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.finish() == digest
}
test "SHA3-512" {
    digest := sha3.sha512(&"abc".bytes())
    digest.str()
        == "b751850b1a57168a5693cd924b6b096e08f621827444f70d884f5d0240d2712e10e116e9192af3c91a7ec57647e3934057340b4cf408d5a56592f8274eec53f0"
    sha3.Digest.parse(&digest.str()) == Some(digest)
    mut hasher := sha3.Sha512.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.finish() == digest
}
test "SHAKE128" {
    hex.print(&sha3.shake128(&"abc".bytes(), 16)) == "5881092dd818bf5cf8a3ddb793fbcba7"
    mut hasher := sha3.Shake128.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.bytes(1000) == sha3.shake128(&"abc".bytes(), 1000)
}
test "SHAKE256" {
    hex.print(&sha3.shake256(&"abc".bytes(), 16)) == "483366601360a8771c6863080cc4114d"
    mut hasher := sha3.Shake256.new()
    hasher.push!(&"a".bytes())
    hasher.push!(&"bc".bytes())
    hasher.bytes(1000) == sha3.shake256(&"abc".bytes(), 1000)
}
```
