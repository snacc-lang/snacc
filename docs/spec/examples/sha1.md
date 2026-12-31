# std.crypto.sha1

```test
use std.crypto.sha1

test "for old protocols" {
    "{sha1.sha1(&"abc".bytes())}" == "a9993e364706816aba3e25717850c26c9cd0d89d"
}
```
