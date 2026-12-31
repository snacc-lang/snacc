# std.encoding.utf16

Converts between strings and UTF-16 bytes, for files and APIs that use it, as much of Windows does. The byte order is the `Order` of [`std.encoding.binary`](binary.md), little-endian by default. A byte order mark at the start of the input overrides it and is not part of the text.

| Function | Gives |
|---|---|
| `parse(&bytes, order = Little)` | `Result(str, utf16.Error)`. The error's `at` is the byte of an unpaired surrogate or a leftover last byte |
| `lossy(&bytes, order = Little)` | `str`, with U+FFFD for each of those |
| `print(&text, order = Little, marked = False)` | `Result(List(u8), utf16.Error)`, with a byte order mark if `marked`. It fails where the text is not UTF-8 |
| `order(&bytes)` | `Option(Order)`, from a byte order mark at the start |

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
