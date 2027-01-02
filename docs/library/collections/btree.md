# std.btree

`btree.TreeMap(K, V)` and `btree.TreeSet(T)` keep their keys sorted by `<`. Use them for range queries and nearest keys. Otherwise [`maps.Map`](maps.md) is faster, and it keeps insertion order.

A `TreeMap` has the methods of a `maps.Map`, and a `TreeSet` those of a [`maps.Set`](maps.md). Both add what goes by order: the first and last, the nearest key with `floor` and `ceil`, and a `range(from, to)` with `from <= key < to`. `snacc doc btree` shows them.

## Example

```test
use std.btree

test "a map in order" {
    mut all := btree.TreeMap.from(&[(30, "c"), (10, "a")])
    all.set(20, "b")
    all.entry(40, "") = "d"
    all.len() == 4 and all.has(20) and all.get(30) == Some("c")
    all.keys().list() == [10, 20, 30, 40] and all.values().list() == ["a", "b", "c", "d"]
    all.first() == Some((10, "a")) and all.last() == Some((40, "d"))
    all.floor(25) == Some((20, "b")) and all.ceil(25) == Some((30, "c"))
    mut seen: List(int) = []
    for (key, _) in all.range(15, 40) { seen.push(key) }
    seen == [20, 30]
    for (key, _) in all.pairs() { seen.push(key) }
    seen.len() == 6 and all.remove(10) == Some("a")
    all.clear()
    all.len() == 0
}
test "change where it is" {
    mut all := btree.TreeMap.from(&[(2, "b"), (1, "a")])
    all.entry_with(3, () -> str { "c" }) = "d"
    all.change(1, (v) { v = "{v}{v}" }) is Some(_)
    all.change_all((key, v) { v = "{key}{v}" })
    all.pair(2) == Some((2, "2b"))
    all.pop_first() == Some((1, "1aa")) and all.pop_last() == Some((3, "3d"))
    all.len() == 1
}
test "change many" {
    mut all := btree.TreeMap.from(&[(2, "b"), (1, "a")])
    all.extend(&btree.TreeMap.from(&[(3, "c")]))
    all.retain((key, _value) { key != 2 })
    all.map((key, value) { "{key}{value}" }).values().list() == ["1a", "3c"]
    all.range(1, 3).list() == [(1, "a")]
    mut set := btree.TreeSet.from(&[1, 2, 3])
    set.retain((n) { n != 2 })
    set.list() == [1, 3]
}
test "a set in order" {
    mut all := btree.TreeSet.from(&[3, 1])
    all.add_new(2) and not all.add_new(1)
    all.list() == [1, 2, 3] and all.first() == Some(1) and all.last() == Some(3)
    all.floor(0) == None and all.ceil(0) == Some(1) and all.has(2) and all.len() == 3
    mut sum := 0
    for n in all.range(2, 9) { sum += n }
    for n in all.items() { sum += n }
    sum == 11 and all.remove(2)
    all.clear()
    all.len() == 0
}
test "two sets" {
    mut a := btree.TreeSet.from(&[3, 1])
    b := btree.TreeSet.from(&[2, 3])
    a.union(&b).list() == [1, 2, 3] and a.intersection(&b).list() == [3]
    a.difference(&b).list() == [1] and a.symmetric_difference(&b).list() == [1, 2]
    not a.is_subset(&b) and not a.is_disjoint(&b)
    a.extend(&b)
    b.is_subset(&a)
}
test "new ones" {
    mut map: btree.TreeMap(str, int) = btree.TreeMap.new()
    mut set: btree.TreeSet(str) = btree.TreeSet.new()
    map.set("a", 1)
    set.add_new("a") and map.len() == 1
}
```
