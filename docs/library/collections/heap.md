# std.heap

`heap.Heap(T)` is a priority queue: you always take out the smallest item by `<`. It works with numbers, strings, tuples, or a type with its own `<`.

| Function | Gives |
|---|---|
| `new()`, `from(items)` | an empty heap; one that takes over a list, in linear time |
| `len()`, `peek()` | `int`; `Option(&T)`, the smallest |
| `push!(item)`, `pop!()` | nothing; `Option(T)`, the smallest, removed |
| `swap!(item)` | `T`: adds `item` and removes the smallest, in one step |
| `drain!()`, `clear!()` | `List(T)`, all items in order; nothing |
| `items()` | `&List(T)`, all items in no particular order |
| `retain!(fits)`, `extend!(&other)` | nothing. Drops what doesn't fit, or adds copies, in linear time |

To take out the largest first, wrap items in `heap.Reverse(x)`. `.item` gives you `x` back.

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
test "look and change" {
    mut queue := heap.Heap.from([5, 1, 4])
    queue.items().len() == 3 and queue.items().has(4)
    queue.retain!((n) { n > 1 })
    queue.extend!(&heap.Heap.from([2]))
    queue.drain!() == [2, 4, 5]
}
test "the greatest first" {
    mut queue: heap.Heap(heap.Reverse(int)) = heap.Heap.new()
    for n in [5, 1, 9] { queue.push!(heap.Reverse(n)) }
    queue.pop!() == Some(heap.Reverse(9))
}
```
