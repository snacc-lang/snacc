# std.parallel

Work on all cores. The result is that of one core.

| Function | Gives |
|---|---|
| `map(&items, (item) { .. })` | `List(R)`, the result of each item, in their order |
| `map_or(&items, (item, stop) { .. }, () { .. })` | the same. An item can call `stop.now()`: once the items in front of it are done, the last function runs and ends the program |
| `extend(&mut out, &items, (item) { count }, (item, i) { .. })` | nothing. Adds so many results of each item to `out`, in their order. A count below 0 panics |
| `each(&mut items, (item) { .. })` | nothing. The function gets a `&mut` of each item |
| `both(() { .. }, () { .. })` | `(A, B)`, the results of two functions |

- The functions and the items may hold nothing that has a `drop!`, no `any` and no function that is only known when the program runs. So no order of the calls can be seen, and no capability is needed.
- When several items panic, the first one is told, with the calls that led to it.
- It needs more memory than one core does, and how deep calls can go differs a little from item to item.
- A call costs up to 30 microseconds, so less work than that is faster on one core.

```
use std.parallel

sizes := (texts: &List(str)) -> List(int) { parallel.map(texts, (text) { text.len() }) }
```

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
