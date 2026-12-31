# std.encoding.base64

Turns bytes into base64 text and back, four characters for every three bytes.

| Function | Gives |
|---|---|
| `base64.print(&bytes, url = False, padded = None)` | `str` |
| `base64.parse(&text, url = False, padded = None)` | `Option(List(u8))`. It accepts only what `print` would write |

With `url = True` both use the URL and file name safe form: `-` and `_` instead of `+` and `/`.

`padded` says whether `=` fills up to a whole group of four. Left out, it does what is usual: padding without `url`, none with it. SSH fingerprints leave it off (`padded = Some(False)`), and Python writes it in URLs too (`url = True, padded = Some(True)`).

## Example

```test
use std.encoding.base64

test "bytes as base64" {
    base64.print(&"hello".bytes()) == "aGVsbG8="
    base64.parse("aGVsbG8=") == Some("hello".bytes())
    base64.print(&[251, 255]) == "+/8="
    base64.print(&[251, 255], url = True) == "-_8"
    base64.print(&[251, 255], padded = Some(False)) == "+/8"
    base64.parse("-_8=", url = True, padded = Some(True)) == Some([251, 255])
}
```
