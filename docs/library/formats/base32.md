# std.encoding.base32

Write bytes as text that people can read out and type: it uses one case only. It is longer than [base64](base64.md), with eight characters for five bytes.

| Function | Returns |
|---|---|
| `base32.print(&bytes)` | `str` |
| `base32.parse(&text)` | `Result(List(u8), base32.Error)` |

Both take an `alphabet` and `padded = True`, which have to be the same for writing and reading.

- `Standard` is the usual alphabet, and `Hex` sorts as the bytes do.
- `Crockford` is for people. It leaves out letters that look like digits, has no padding, reads either case, and skips `-`.
- `padded = False` leaves out the `=` at the end.

For a secret, take [`std.secret.text`](../crypto/secret.md#stdsecrettext): how long this takes depends on the bytes.

## Example

```test
use std.encoding.base32

test "bytes in five bits each" {
    base32.print(&"foo".bytes()) == "MZXW6==="
    base32.print(&"foo".bytes(), base32.Alphabet.Crockford) == "CSQPY"
    base32.parse("MZXW6", padded = False) == Ok("foo".bytes())
}
```
