# std.btree

`btree.TreeMap(K, V)` and `btree.TreeSet(T)` keep their keys sorted by `<`. Use them for range queries and nearest keys. Otherwise [`maps.Map`](maps.md) is faster, and it keeps insertion order.

| Function of `TreeMap(K, V)` | Gives |
|---|---|
| `new()`, `from(&pairs)`, `len()` | as for `maps.Map` |
| `has(key)`, `get(key)`, `set!(key, value)`, `entry!(key, start)`, `remove!(key)`, `clear!()` | as for `maps.Map` |
| `entry_with!`, `change!`, `change_all!`, `pair` | as for `maps.Map` |
| `pop_first!()`, `pop_last!()` | `Option((K, V))`, takes out the least or the greatest |
| `first()`, `last()` | `Option((&K, &V))`, the least and the greatest |
| `floor(key)`, `ceil(key)` | the pair with the greatest key `<= key`, and with the smallest key `>= key` |
| `pairs()`, `range(from, to)` | the pairs in order: all, or those with `from <= key < to` |
| `keys()`, `values()` | copies, in key order |
| `retain!(fits)`, `extend!(&other)`, `map(to)` | as for `maps.Map` |
| `pairs().list()`, `range(from, to).list()` | `List((K, V))`, copies of the pairs |

`TreeSet(T)` has `new()`, `from(&items)`, `len()`, `has`, `push!` (returns whether it was new), `remove!`, `retain!`, `clear!`, `first()`, `last()`, `pop_first!()`, `pop_last!()`, `floor`, `ceil`, `items()`, `range(from, to)` and `list()`.

It combines like [`maps.Set`](maps.md): `extend!(&other)`, the new sets `union`, `intersection`, `difference` and `symmetric_difference`, and `is_subset` and `is_disjoint`. All take another `TreeSet`.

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
test "change where it is" {
    mut all := btree.TreeMap.from(&[(2, "b"), (1, "a")])
    all.entry_with!(3, () -> str { "c" }) = "d"
    all.change!(1, (v) { v = "{v}{v}" }) is Some(_)
    all.change_all!((key, v) { v = "{key}{v}" })
    all.pair(2) == Some((2, "2b"))
    all.pop_first!() == Some((1, "1aa")) and all.pop_last!() == Some((3, "3d"))
    all.len() == 1
}
test "change many" {
    mut all := btree.TreeMap.from(&[(2, "b"), (1, "a")])
    all.extend!(&btree.TreeMap.from(&[(3, "c")]))
    all.retain!((key, _value) { key != 2 })
    all.map((key, value) { "{key}{value}" }).values() == ["1a", "3c"]
    all.range(1, 3).list() == [(1, "a")]
    mut set := btree.TreeSet.from(&[1, 2, 3])
    set.retain!((n) { n != 2 })
    set.list() == [1, 3]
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
test "two sets" {
    mut a := btree.TreeSet.from(&[3, 1])
    b := btree.TreeSet.from(&[2, 3])
    a.union(&b).list() == [1, 2, 3] and a.intersection(&b).list() == [3]
    a.difference(&b).list() == [1] and a.symmetric_difference(&b).list() == [1, 2]
    not a.is_subset(&b) and not a.is_disjoint(&b)
    a.extend!(&b)
    b.is_subset(&a)
}
test "new ones" {
    mut map: btree.TreeMap(str, int) = btree.TreeMap.new()
    mut set: btree.TreeSet(str) = btree.TreeSet.new()
    map.set!("a", 1)
    set.push!("a") and map.len() == 1
}
```
