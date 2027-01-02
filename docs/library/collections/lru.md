# std.lru

`lru.Cache(K, V)` is a cache that holds at most `most` entries. When it is full, a new entry evicts the least recently used one, and `set` returns it. `snacc doc lru` shows what it can do.

- A key can be anything that `==` compares, but floats and what holds one.
- `get`, `change`, `set` and both forms of `entry` count as a use. `peek` and `has` only look.
- A cache isn't shared between threads by itself. To share one, put it in a [`Shared`](../concurrency/tasks.md#tasksshared).

## Example

```test
use std.lru

test "a cache of two" {
    mut cache: lru.Cache(str, int) = lru.Cache.new(2)
    _ = cache.set("a", 1)
    _ = cache.set("b", 2)
    cache.get("a") == Some(1) and cache.peek("b") == Some(2)
    cache.set("c", 3) == Some(("b", 2))
    cache.order() == ["c", "a"] and cache.len() == 2 and cache.has("a")
    cache.retain((_key, value) { value > 0 })
    cache.remove("a") == Some(1)
    cache.evict() == Some(("c", 3))
    cache.clear()
    cache.len() == 0
}
test "made once" {
    mut squares: lru.Cache(int, int) = lru.Cache.new(8)
    squares.entry_with(3, () -> int { 9 }) += 0
    squares.entry(4, 16) += 0
    squares.change(3, (n) { n += 1 }) is Some(_)
    squares.peek(3) == Some(10) and squares.peek(4) == Some(16)
}
```
