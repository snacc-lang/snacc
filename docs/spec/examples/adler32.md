# std.hash.adler32

```test
use std.hash.adler32

test "in one piece and in two" {
    adler32.of(&"Wikipedia".bytes()) == 0x11E60398
    first := adler32.of(&"Wiki".bytes())
    adler32.of(&"pedia".bytes(), before = first) == 0x11E60398
    // A part of a list, without a copy of it.
    adler32.of_slice(&"Wikipedia".bytes(), 0, 4) == first
}
```
