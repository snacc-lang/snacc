# std.sort

```test
use std.sort

test "in order" {
    [3, 1, 2].sorted() == [1, 2, 3]
    ["ccc", "a", "bb"].sorted_on((text) { text.len() }) == ["a", "bb", "ccc"]
    [3, 1, 2].sorted_by((a, b) { a > b }) == [3, 2, 1]
    [1, 2, 2].is_sorted()
}
test "in place" {
    mut xs := [3, 1, 2]
    xs.sort!()
    xs == [1, 2, 3]
    xs.sort_by!((a, b) { a > b })
    xs == [3, 2, 1]
    xs.sort_on!((n) { n % 3 })
    xs == [3, 1, 2]
}
test "binary search" {
    [1, 3, 5].search(&3) == Ok(1)
    // Where it would go.
    [1, 3, 5].search(&4) == Err(2)
    // By a key: the first that is not below 3.
    [(1, "a"), (3, "b")].partition_point((one) { (n, _) := one, n < 3 }) == 1
}
```
