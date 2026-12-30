# std.crypto.keys

```test
use std.crypto.keys
use std.testing

test "made and kept" {
    // `sys.random` in a program.
    key: keys.Key(32) = keys.Key.random(&testing.entropy(1))
    key.str() == "Key"
    keys.Key.from(key.reveal())? == key
    wrong: Option(keys.Key(16)) = keys.Key.from(key.reveal())
    wrong == None
}
```
