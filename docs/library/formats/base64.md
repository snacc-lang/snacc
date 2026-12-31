# std.encoding.base64

`base64.print(&bytes)` and `base64.parse(&text)` do the same with four characters for three bytes. With `url = True` they write and read what addresses and file names want: `-` and `_` instead of `+` and `/`, and no `=` at the end. Only what `print` writes is read.

## Example

```test
use std.encoding.base64

test "bytes as base64" {
    base64.print(&"hello".bytes()) == "aGVsbG8="
    base64.parse("aGVsbG8=") == Some("hello".bytes())
    base64.print(&[251, 255]) == "+/8="
    base64.print(&[251, 255], url = True) == "-_8"
}
```
