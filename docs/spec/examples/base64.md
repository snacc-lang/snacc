# std.encoding.base64

```test
use std.encoding.base64

test "bytes as base64" {
    base64.print(&"hello".bytes()) == "aGVsbG8="
    base64.parse("aGVsbG8=") == Some("hello".bytes())
    base64.print(&[251, 255]) == "+/8="
    base64.print(&[251, 255], url = True) == "-_8"
}
```
