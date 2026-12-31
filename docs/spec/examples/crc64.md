# std.hash.crc64

```test
use std.hash.crc64

test "in one piece and in two" {
    crc64.of(&"123456789".bytes()) == 0x995DC9BBDF1939FA
    first := crc64.of(&"12345".bytes())
    crc64.of(&"6789".bytes(), before = first) == 0x995DC9BBDF1939FA
    crc64.of_slice(&"<123456789>".bytes(), 1, 10) == 0x995DC9BBDF1939FA
}
```
