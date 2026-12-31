# std.deque

`deque.Deque(T)` is a double-ended queue, for when you add or take items at both ends. `push!` and `pop!` work at the back, as on a list.

| Function | Gives |
|---|---|
| `new()`, `from(&items)`, `len()` | an empty one; copies of these; `int` |
| `push!(item)`, `push_front!(item)` | nothing |
| `pop!()`, `pop_front!()` | `Option(T)`, taken from the back, or the front |
| `get(at)`, `first()`, `last()` | `Option(&T)`, counted from the front |
| `at!(at)` | `&mut T` of an existing position |
| `items()`, `list()` | the items front to back, borrowed one by one, or copied into a list |
| `has(item)` | `bool` |
| `retain!(fits)`, `extend!(&other)`, `clear!()` | nothing. Drops what doesn't fit, adds copies at the back, or drops all |

## Example

```test
use std.deque

test "both ends" {
    mut queue := deque.Deque.from(&[2, 3])
    queue.push_front!(1)
    queue.push!(4)
    queue.len() == 4 and queue.first() == Some(1) and queue.last() == Some(4)
    queue.get(1) == Some(2) and queue.list() == [1, 2, 3, 4]
    queue.at!(0) += 10
    queue.pop_front!() == Some(11) and queue.pop!() == Some(4)
    mut sum := 0
    for n in queue.items() { sum += n }
    sum == 5
    queue.clear!()
    queue.len() == 0
}
test "look and change" {
    mut queue := deque.Deque.from(&[1, 2, 3])
    queue.extend!(&deque.Deque.from(&[4]))
    queue.has(4) and not queue.has(5)
    queue.retain!((n) { n % 2 == 0 })
    queue.list() == [2, 4]
}
test "a new one" {
    mut queue: deque.Deque(str) = deque.Deque.new()
    queue.push!("a")
    queue.pop_front!() == Some("a") and queue.pop_front!() == None
}
```
