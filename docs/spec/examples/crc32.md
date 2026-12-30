# std.hash.crc32

```test
use std.hash.crc32

test "in one piece and in two" {
    crc32.of(&"123456789".bytes()) == 0xCBF43926
    first := crc32.of(&"12345".bytes())
    crc32.of(&"6789".bytes(), before = first) == 0xCBF43926
    crc32.of_slice(&"<123456789>".bytes(), 1, 10) == 0xCBF43926
}
```
