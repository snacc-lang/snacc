# std.bytes

Searches a `List(u8)` the way `std.strings` searches a `str`, so you don't have to make a string first: `bytes.find(&list, "\n")`.

| Function | Gives |
|---|---|
| `find(src, what: &str)`, `find_last(src, what: &str)` | `Option(int)`, the first and the last position in the list |
| `count(src, what: &str)` | `int`, how often it occurs, without overlaps |

The last two arguments, `from` and `to`, search only that part. `from` outside the list panics, and `to` stops at its end. A `to` before `from` panics.

Searching for one byte takes a step per 64 bytes of input. A longer `what` checks two of its rarer bytes, 16 positions at a time. No input makes it slow.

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
