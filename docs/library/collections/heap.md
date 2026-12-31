# std.heap

`heap.Heap(T)` gives first the least by `<`: of numbers, strings, tuples, or a type with a `<` of its own.

| Function | Gives |
|---|---|
| `new()`, `from(items)` | an empty one; one of a list, which it takes over, in linear time |
| `len()`, `peek()` | `int`; `Option(&T)`, the first |
| `push!(item)`, `pop!()` | nothing; `Option(T)`, the first, taken out |
| `swap!(item)` | `T`: puts `item` in and takes the first out, in one step |
| `drain!()`, `clear!()` | `List(T)`, all of them in order; nothing |

For the greatest first, the items are `heap.Reverse(x)`, and `.item` is `x` again.

```parts
use std.heap

// The three greatest, in memory for three.
top := (all: &List(int)) -> List(int) {
    mut kept: heap.Heap(int) = heap.Heap.new()
    for n in all {
        kept.push!(n)
        if kept.len() > 3 { _ = kept.pop!() }
    }
    kept.drain!()
}
```

## Example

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
