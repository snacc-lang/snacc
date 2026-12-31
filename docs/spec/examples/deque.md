# std.deque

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
test "a new one" {
    mut queue: deque.Deque(str) = deque.Deque.new()
    queue.push!("a")
    queue.pop_front!() == Some("a") and queue.pop_front!() == None
}
```
