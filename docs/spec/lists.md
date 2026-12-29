# Lists

What `std` adds to `List(T)`. What every list has is in the [library](library.md).

## std.lists
What it has no function for is a `for`.

| Function | Needs | Gives |
|---|---|---|
| `map(to: (&T) -> U)` | nothing | `List(U)`, one for each |
| `filter(fits: (&T) -> bool)` | nothing | `List(T)`, copies of those that fit |
| `any(fits)`, `all(fits)` | nothing | `bool` |
| `find(fits)` | nothing | `Option(int)`, where the first one stands |
| `first()`, `last()` | nothing | `Option(&T)` |
| `least()`, `most()` | `T: Ord` | `Option(&T)`, the first of them when there are several |
| `sum()` | `T: Number` | `T` |
| `slice(from: int, to: int)` | nothing | `List(T)`, copies up to, not including, `to`. Both have to be in the list, in this order |
| `insert!(at: int, item: T)`, `remove!(at: int)` | a place that is there | nothing; the item, and all behind it move |
| `reverse!()` | nothing | nothing |

## std.sort
Items that are equal keep their order.

| Function | Needs | Gives |
|---|---|---|
| `sort!()`, `sorted()` | `T: Ord` | nothing; a sorted copy |
| `search(item: &T)` | `T: Ord`, a sorted list | `Ok(place)`, or `Err(place)` where it would go |
| `sort_by!(before: (&T, &T) -> bool)` | nothing | nothing |
