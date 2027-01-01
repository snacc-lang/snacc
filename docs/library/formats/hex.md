# std.encoding.hex

Turns bytes into hex text and back.

| Function | Gives |
|---|---|
| `hex.print(&bytes)` | `str`, two lowercase digits for each byte |
| `hex.parse(&text)` | `Result(List(u8), hex.Error)`. Both cases of digits are read |

For a secret, take [`std.secret.text`](../crypto/secret.md#stdsecrettext): how long this takes depends on the bytes.

## Example

```test
use std.encoding.hex

test "bytes as hex" {
    hex.print(&[1, 255]) == "01ff"
    hex.parse("01FF") == Ok([1, 255])
    hex.parse("1") is Err(_)
}
```
