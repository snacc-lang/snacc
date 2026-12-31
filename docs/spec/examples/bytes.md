# std.bytes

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
