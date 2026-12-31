# std.encoding.hex

`hex.print(&bytes)` gives two hex digits for each byte, and `hex.parse(&text)` an `Option(List(u8))`.

## Example

```test
use std.encoding.hex

test "bytes as hex" {
    hex.print(&[1, 255]) == "01ff"
    hex.parse("01FF") == Some([1, 255])
    hex.parse("1") == None
}
```
