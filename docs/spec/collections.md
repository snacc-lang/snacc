# Heaps, queues, ordered maps, bit sets and caches

What a `List`, a [map](std.md#stdmaps) or a `Set` does not do well. Each is asked for by its module.

| Module | For | Cost of one step |
|---|---|---|
| `std.heap` | always taking the least next: a priority queue | grows with the logarithm |
| `std.deque` | adding and taking at both ends: a queue | constant on average |
| `std.btree` | keys in order: ranges and nearest keys | logarithm, and a shift within a block |
| `std.bitset` | a set of small numbers | constant |
| `std.lru` | a cache of a fixed size | constant |

## std.heap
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

## std.deque
`deque.Deque(T)` is a queue with two ends. `push!` and `pop!` work at the back as on a list.

| Function | Gives |
|---|---|
| `new()`, `from(&items)`, `len()` | an empty one; copies of these; `int` |
| `push!(item)`, `push_front!(item)` | nothing |
| `pop!()`, `pop_front!()` | `Option(T)`, taken from the back, or the front |
| `get(at)`, `first()`, `last()` | `Option(&T)`, counted from the front |
| `at!(at)` | `&mut T`, a place that is there |
| `items()`, `list()` | the items from front to back, borrowed one by one, or copied into a list |
| `clear!()` | nothing |

## std.btree
`btree.TreeMap(K, V)` and `btree.TreeSet(T)` keep their keys in order, by `<`. A `maps.Map` is faster and keeps the order in which keys came.

| Function of `TreeMap(K, V)` | Gives |
|---|---|
| `new()`, `from(&pairs)`, `len()` | as for `maps.Map` |
| `has(key)`, `get(key)`, `set!(key, value)`, `entry!(key, start)`, `remove!(key)`, `clear!()` | as for `maps.Map` |
| `first()`, `last()` | `Option((&K, &V))`, the least and the greatest |
| `floor(key)`, `ceil(key)` | the pair with the greatest key up to `key`, and with the least from `key` on |
| `pairs()`, `range(from, to)` | the pairs in order: all, or those with `from <= key < to` |
| `keys()`, `values()` | copies, in the order of the keys |

`TreeSet(T)` has `new()`, `from(&items)`, `len()`, `has`, `push!` (whether it was new), `remove!`, `clear!`, `first()`, `last()`, `floor`, `ceil`, `items()`, `range(from, to)` and `list()`.

## std.bitset
`bitset.BitSet` holds numbers from 0 on, in as many bits as the largest one needs. It has the names of `maps.Set`: `new()`, `from(&items)`, `len()`, `has(n)`, `push!(n)`, `remove!(n)`, `clear!()`, `union`, `intersection`, `difference`, `is_subset`. `items()` goes through it, the least first, `list()` gives that as a list, and `next(from)` the least one from `from` on.

## std.lru
`lru.Cache(K, V)` holds at most `room` entries. When a new one needs room, the one that was used longest ago goes, and `set!` gives it back. Keys are anything that `==` compares.

| Function | Gives |
|---|---|
| `new(room)` | an empty one. A room below 1 panics |
| `get!(key)` | `Option(&V)`, and the entry counts as used now |
| `peek(key)`, `has(key)`, `len()` | without counting as a use |
| `set!(key, value)` | `Option((K, V))`, what had to go |
| `remove!(key)`, `evict!()` | `Option(V)` of that key; `Option((K, V))`, the oldest |
| `order()` | `List(K)`, the most recently used first |
| `clear!()` | nothing |

It is not shared between threads by itself: put it behind a lock of [concurrency](concurrency.md).
