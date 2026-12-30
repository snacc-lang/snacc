# std.encoding.hex

```test
use std.encoding.hex

test "bytes as hex" {
    hex.print(&[1, 255]) == "01ff"
    hex.parse("01FF") == Some([1, 255])
    hex.parse("1") == None
}
```
