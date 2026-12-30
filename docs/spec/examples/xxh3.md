# std.hash.xxh3

```test
use std.hash.xxh3

test "64 and 128 bits" {
    bytes := "".bytes()
    xxh3.of(&bytes) == 0x2D06800538D394C2
    wide := xxh3.of128(&bytes, seed = 0)
    wide.low == 0x6001C324468D497F
    wide.high != wide.low
}
```
