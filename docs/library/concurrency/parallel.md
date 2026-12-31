# std.parallel

Spreads computation over all cores, with the same result as on one. For work that mostly waits, such as network or file I/O, use [std.tasks](tasks.md).

```
use std.parallel

sizes := (texts: &List(str)) -> List(int) { parallel.map(texts, (text) { text.len() }) }
```

| Function | Gives |
|---|---|
| `map(&items, (item) { .. })` | `List(R)`, the result of each item, in their order |
| `map_or(&items, (item, stop) { .. }, () { .. })` | the same. An item can call `stop.now()`: once the items in front of it are done, the last function runs and ends the program |
| `extend(&mut out, &items, (item) { count }, (item, i) { .. })` | nothing. Adds so many results of each item to `out`, in their order. A count below 0 panics |
| `each(&mut items, (item) { .. })` | nothing. The function gets a `&mut` of each item |
| `each_or(&mut items, (item, stop) { .. }, () { .. })` | `each` that can end early, like `map_or` |
| `both(() { .. }, () { .. })` | `(A, B)`, the results of two functions |
| `cores()` | how many threads these work with at most |

## Rules and costs

- A result of `map_or` can't keep a reference to `stop`.
- The functions and items may hold nothing with a `drop!`, no `any` and no function that is only known at run time. So the order of the calls can't be observed, and you need no capability.
- When several items panic, you get the report of the first one, with its call stack.
- It uses more memory than one core, and the maximum call depth varies a little between items.
- A call costs up to 30 microseconds, so less work than that is faster on one core.

## Example

```test
use std.parallel

test "on all cores" {
    parallel.map(&[1, 2, 3], (n) { n * n }) == [1, 4, 9]
    parallel.both(() { 1 + 1 }, () { "b" }) == (2, "b")
}
test "in place" {
    mut xs := [1, 2, 3]
    parallel.each(&mut xs, (n) { n = n * 10 })
    xs == [10, 20, 30]
}
test "an early end in place" {
    mut xs := [1, 2]
    parallel.each_or(&mut xs, (n, stop) { if n > 9 { stop.now() } else { n += 1 } }, () { panic("too large") })
    xs == [2, 3]
    parallel.cores() > 0
}
test "several results of each" {
    mut out: List(int) = []
    parallel.extend(&mut out, &[2, 0, 1], (n) { n.copy() }, (n, i) { n * 10 + i })
    out == [20, 21, 10]
}
test "an early end" {
    // A bad item would call `stop.now()`, and the program ends with the last function.
    parallel.map_or(&[1, 2], (n, stop) { { n > 9 => stop.now(), n + 1 } }, () { panic("too large") }) == [2, 3]
}
```
