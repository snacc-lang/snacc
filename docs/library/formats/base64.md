# std.encoding.base64

Turns bytes into base64 text and back, four characters for every three bytes.

| Function | Gives |
|---|---|
| `base64.print(&bytes, url = False, padded = None)` | `str` |
| `base64.parse(&text, url = False, padded = None)` | `Result(List(u8), base64.Error)`. It accepts only what `print` would write |

With `url = True` both use the URL and file name safe form: `-` and `_` instead of `+` and `/`.

`padded` says whether `=` fills up to a whole group of four. Left out, it does what is usual: padding without `url`, none with it. SSH fingerprints leave it off (`padded = Some(False)`), and Python writes it in URLs too (`url = True, padded = Some(True)`).

For a secret, take [`std.secret.text`](../crypto/secret.md#stdsecrettext): how long this takes depends on the bytes.

## Example

```test
use std.encoding.base64

test "bytes as base64" {
    base64.print(&"hello".bytes()) == "aGVsbG8="
    base64.parse("aGVsbG8=") == Ok("hello".bytes())
    base64.print(&[251, 255]) == "+/8="
    base64.print(&[251, 255], url = True) == "-_8"
    base64.print(&[251, 255], padded = Some(False)) == "+/8"
    base64.parse("-_8=", url = True, padded = Some(True)) == Ok([251, 255])
}
```
