# std.ranges

Adds what a list has for making and asking to [ranges](../../language/values.md#ranges), with no list of the numbers made first. Without `use`, a range has `len`, `has`, `rev`, `step_by` and `for`.

| Function | Gives |
|---|---|
| `list()` | `List(int)`, the numbers |
| `map(to: (int) -> U)` | `List(U)`, one for each |
| `filter(fits: (int) -> bool)` | `List(int)`, those that fit |
| `fold(start: A, with: (A, int) -> A)` | `A`, one value out of all |
| `any(fits)`, `all(fits)` | `bool` |
| `count_by(fits)` | `int` |
| `sum()` | `int`, 0 when empty |

```test
use std.ranges

test "a range like a list" {
    (1..=3).map((i) { i * i }) == [1, 4, 9]
    (0..10).filter((i) { i % 3 == 0 }) == [0, 3, 6, 9]
    (1..=4).fold("", (out, i) { "{out}{i}" }) == "1234"
    (0..5).any((i) { i == 3 }) and (0..5).all((i) { i < 5 })
    (0..10).count_by((i) { i > 6 }) == 3
    (1..=100).sum() == 5050
    (3..6).list() == [3, 4, 5]
}
```

## Chains
A chain that begins at a range is [one loop](lists.md#chains), as on a list: `(0..n).map(..).filter(..).count_by(..)` makes no list on the way.
