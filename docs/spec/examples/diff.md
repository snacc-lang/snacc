# std.diff

```test
use std.diff

test "two texts" {
    diff.lines("a\nb", "a\nc") == [diff.Same("a"), diff.Removed("b"), diff.Added("c")]
    diff.print("a\nb", "a\nc") == "  a\n- b\n+ c"
    diff.print("1\n2\n3", "1\n2\nx", around = 0) == "...\n- 3\n+ x"
}
```
