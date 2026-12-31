# std.heap

```test
use std.heap

test "the least first" {
    mut queue := heap.Heap.from([5, 1, 4])
    queue.push!(2)
    queue.len() == 4 and queue.peek() == Some(1)
    queue.pop!() == Some(1)
    queue.swap!(3) == 2
    queue.drain!() == [3, 4, 5]
    queue.clear!()
    queue.pop!() == None
}
test "the greatest first" {
    mut queue: heap.Heap(heap.Reverse(int)) = heap.Heap.new()
    for n in [5, 1, 9] { queue.push!(heap.Reverse(n)) }
    queue.pop!() == Some(heap.Reverse(9))
}
```
