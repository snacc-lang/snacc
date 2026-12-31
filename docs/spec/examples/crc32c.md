# std.hash.crc32c

```test
use std.hash.crc32c

test "in one piece and in two" {
    crc32c.of(&"123456789".bytes()) == 0xE3069283
    first := crc32c.of(&"12345".bytes())
    crc32c.of(&"6789".bytes(), before = first) == 0xE3069283
    crc32c.of_slice(&"<123456789>".bytes(), 1, 10) == 0xE3069283
}
```
