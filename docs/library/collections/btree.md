# std.btree

`btree.TreeMap(K, V)` and `btree.TreeSet(T)` keep their keys sorted by `<`. Use them for range queries and nearest keys. Otherwise [`maps.Map`](maps.md) is faster, and it keeps insertion order.

| Function of `TreeMap(K, V)` | Gives |
|---|---|
| `new()`, `from(&pairs)`, `len()` | as for `maps.Map` |
| `has(key)`, `get(key)`, `set!(key, value)`, `entry!(key, start)`, `remove!(key)`, `clear!()` | as for `maps.Map` |
| `first()`, `last()` | `Option((&K, &V))`, the least and the greatest |
| `floor(key)`, `ceil(key)` | the pair with the greatest key `<= key`, and with the smallest key `>= key` |
| `pairs()`, `range(from, to)` | the pairs in order: all, or those with `from <= key < to` |
| `keys()`, `values()` | copies, in key order |

`TreeSet(T)` has `new()`, `from(&items)`, `len()`, `has`, `push!` (returns whether it was new), `remove!`, `clear!`, `first()`, `last()`, `floor`, `ceil`, `items()`, `range(from, to)` and `list()`.

## Example

```test
use std.btree

test "a map in order" {
    mut all := btree.TreeMap.from(&[(30, "c"), (10, "a")])
    all.set!(20, "b")
    all.entry!(40, "") = "d"
    all.len() == 4 and all.has(20) and all.get(30) == Some("c")
    all.keys() == [10, 20, 30, 40] and all.values() == ["a", "b", "c", "d"]
    all.first() == Some((10, "a")) and all.last() == Some((40, "d"))
    all.floor(25) == Some((20, "b")) and all.ceil(25) == Some((30, "c"))
    mut seen: List(int) = []
    for (key, _) in all.range(15, 40) { seen.push!(key) }
    seen == [20, 30]
    for (key, _) in all.pairs() { seen.push!(key) }
    seen.len() == 6 and all.remove!(10) == Some("a")
    all.clear!()
    all.len() == 0
}
test "a set in order" {
    mut all := btree.TreeSet.from(&[3, 1])
    all.push!(2) and not all.push!(1)
    all.list() == [1, 2, 3] and all.first() == Some(1) and all.last() == Some(3)
    all.floor(0) == None and all.ceil(0) == Some(1) and all.has(2) and all.len() == 3
    mut sum := 0
    for n in all.range(2, 9) { sum += n }
    for n in all.items() { sum += n }
    sum == 11 and all.remove!(2)
    all.clear!()
    all.len() == 0
}
test "new ones" {
    mut map: btree.TreeMap(str, int) = btree.TreeMap.new()
    mut set: btree.TreeSet(str) = btree.TreeSet.new()
    map.set!("a", 1)
    set.push!("a") and map.len() == 1
}
```
