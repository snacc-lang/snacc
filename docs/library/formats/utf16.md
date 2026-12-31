# std.encoding.utf16

UTF-16 in bytes, of the `Order` of `std.encoding.binary`, with the low byte first when nobody says otherwise. A byte order mark at the start of what is read goes before that, and is no part of the text.

| Function | Gives |
|---|---|
| `parse(&bytes, order = Little)` | `Result(str, utf16.Error)`. The error has `at`, where half of a pair stands alone or a last byte is left over |
| `lossy(&bytes, order = Little)` | `str`, with U+FFFD for each of those |
| `print(&text, order = Little, marked = False)` | `Result(List(u8), utf16.Error)`, with a byte order mark if `marked`. The error is where the text is no UTF-8 |
| `order(&bytes)` | `Option(Order)`, what a byte order mark at the start says |

## Example

```test
use std.encoding.utf16

test "text of Windows" {
    page := utf16.print("h\xC3\xA9", marked = True)?
    page == [0xFF, 0xFE, 'h', 0, 0xE9, 0]
    utf16.order(&page) == Some(utf16.Order.Little)
    utf16.parse(&page) == Ok("h\xC3\xA9")
    utf16.parse(&[0, 'h'], utf16.Big) == Ok("h")
}
test "half of a character" {
    utf16.parse(&['h', 0, 0x3D, 0xD8]) == Err(utf16.Error(2))
    utf16.Error(2).str() == "no character at byte 2"
    utf16.lossy(&['h', 0, 0x3D, 0xD8]) == "h\xEF\xBF\xBD"
}
```
