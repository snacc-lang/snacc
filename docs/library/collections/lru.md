# std.lru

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

It is not shared between threads by itself: put it behind a lock of [concurrency](../concurrency/tasks.md).

## Example

```test
use std.lru

test "a cache of two" {
    mut cache: lru.Cache(str, int) = lru.Cache.new(2)
    _ = cache.set!("a", 1)
    _ = cache.set!("b", 2)
    cache.get!("a") == Some(1) and cache.peek("b") == Some(2)
    cache.set!("c", 3) == Some(("b", 2))
    cache.order() == ["c", "a"] and cache.len() == 2 and cache.has("a")
    cache.remove!("a") == Some(1)
    cache.evict!() == Some(("c", 3))
    cache.clear!()
    cache.len() == 0
}
```
