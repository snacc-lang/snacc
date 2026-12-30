# std.hash

```test
use std.hash

Point := (x: int, y: int)
test "one number for equal values" {
    hash.of(&Point(1, 2)) == hash.of(&Point(1, 2))
    hash.of(&"a") != hash.of(&"b")
}
```
