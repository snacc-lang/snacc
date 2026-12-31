# std.bytes

Searches a `List(u8)` as `std.strings` does a `str`: `bytes.find(&list, "\n")`. The last two arguments, `from` and `to`, ask only for what stands in that part. `from` outside of the list panics, and `to` stops at its end.

| Function | Gives |
|---|---|
| `find(src, what: &str)`, `find_last(src, what: &str)` | `Option(int)`, the first place in the list, and the last |
| `count(src, what: &str)` | `int`, how often it stands there, none of them in another |

One byte takes a step for 64 places, more take two rare bytes at 16 places each. No text makes it slow.

## Example

```test
use std.bytes

test "search" {
    page := "one\ntwo\nthree".bytes()
    bytes.find(&page, "\n") == Some(3)
    bytes.find(&page, "t", from = 5) == Some(8)
    bytes.find(&page, "three", to = 10) == None
    bytes.find_last(&page, "\n") == Some(7)
    bytes.count(&page, "\n") == 2
}
```
