# std.lru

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
