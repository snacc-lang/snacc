# std.encoding.hex

Turns bytes into hex text and back.

| Function | Gives |
|---|---|
| `hex.print(&bytes)` | `str`, two lowercase digits for each byte |
| `hex.parse(&text)` | `Option(List(u8))`, `None` for invalid input. Both cases of digits are read |

## Example

```test
use std.encoding.hex

test "bytes as hex" {
    hex.print(&[1, 255]) == "01ff"
    hex.parse("01FF") == Some([1, 255])
    hex.parse("1") == None
}
```
