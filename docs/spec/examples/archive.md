# std.archive

```test
use std.archive

test "members and what is wrong" {
    archive.Entry("d", kind = archive.Dir).permissions() == 0x1ED
    archive.TooLarge(3).str() == "more than 3 bytes when unpacked"
}
```
