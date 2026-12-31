# std.encoding.base32

`base32.print(&bytes)` writes eight characters for five bytes, and `base32.parse(&text)` reads them. It is longer than [base64](base64.md) and has one case only, so people can read it out and type it. `Alphabet.Crockford` leaves out the letters that look like digits, and `padded = False` leaves out the `=` at the end.

## Example

```test
use std.encoding.base32

test "bytes in five bits each" {
    base32.print(&"foo".bytes()) == "MZXW6==="
    base32.print(&"foo".bytes(), base32.Alphabet.Crockford) == "CSQPY"
    base32.parse("MZXW6", padded = False) == Some("foo".bytes())
}
```
