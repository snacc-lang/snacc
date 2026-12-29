# Concurrency

## std.parallel
Work on all cores. The result is that of one core.

| Function | Gives |
|---|---|
| `map(&items, (item) { .. })` | `List(R)`, the result of each item, in their order |
| `map_or(&items, (item, stop) { .. }, () { .. })` | the same. An item can call `stop.now()`: once the items in front of it are done, the last function runs and ends the program |
| `extend(&var out, &items, (item) { count }, (item, i) { .. })` | nothing. Adds so many results of each item to `out`, in their order |
| `each(&var items, (item) { .. })` | nothing. The function gets a `&var` of each item |
| `both(() { .. }, () { .. })` | `(A, B)`, the results of two functions |

- The functions and the items may hold nothing that has a `drop!`, no `any` and no function that is only known when the program runs. So no order of the calls can be seen, and no capability is needed.
- When several items panic, the first one is told, with the calls that led to it.
- It needs more memory than one core does, and how deep calls can go differs a little from item to item.
- A call costs up to 30 microseconds, so less work than that is faster on one core.

```
use std.parallel

sizes := (texts: &List(str)) -> List(int) { parallel.map(texts, (text) { text.len() }) }
```
