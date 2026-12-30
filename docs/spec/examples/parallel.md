# std.parallel

```test
use std.parallel

test "on all cores" {
    parallel.map(&[1, 2, 3], (n) { n * n }) == [1, 4, 9]
    parallel.both(() { 1 + 1 }, () { "b" }) == (2, "b")
}
test "in place" {
    var xs := [1, 2, 3]
    parallel.each(&var xs, (n) { n = n * 10 })
    xs == [10, 20, 30]
}
test "several results of each" {
    var out: List(int) = []
    parallel.extend(&var out, &[2, 0, 1], (n) { n.copy() }, (n, i) { n * 10 + i })
    out == [20, 21, 10]
}
test "an early end" {
    // A bad item would call `stop.now()`, and the program ends with the last function.
    parallel.map_or(&[1, 2], (n, stop) { { n > 9 => stop.now(), n + 1 } }, () { panic("too large") }) == [2, 3]
}
```
