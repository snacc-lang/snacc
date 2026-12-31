# std.encoding.utf16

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
