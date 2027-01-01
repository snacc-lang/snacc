# std.maps

`Map(K, V)` and `Set(T)` are hash tables that keep insertion order.

```parts
use std.maps

ages := () -> maps.Map(str, int) {
    mut out := maps.Map.new()
    out.set!("ann", 31)
    out
}
```

A key, or an item of a `Set`, can be any type that `==` compares. Every function borrows it, and **only a new key is copied**, so counting the words of a text makes one string for each different word. That holds for a key made on the spot too: it is copied once when it is new. You iterate in insertion order, except that **removing an entry moves the last one into its place**.

## Map

| Function of `Map(K, V)` | Gives |
|---|---|
| `new()`, `from(pairs: &List((K, V)))`, `len()` | an empty map; one with these; `int` |
| `has(key: &K)`, `get(key: &K)` | `bool`; `Option(&V)` |
| `find(key: &K)` | `Option(int)`, where the key stands in `keys()` |
| `pair(key: &K)` | `Option((&K, &V))`, the stored key with its value |
| `set!(key: &K, value: V)`, `extend!(other: &Map(K, V))` | nothing. The later value wins |
| `entry!(key: &K, start: V)` | `&mut V` of the value in the map, inserting `start` first if the key is missing: `counts.entry!(word, 0) += 1` |
| `entry_with!(key: &K, make: () -> V)` | the same, and `make` runs only when the key is missing: `groups.entry_with!(name, () -> List(int) { [] }).push!(n)` |
| `change!(key: &K, how: (&mut V) -> R)` | `Option(R)`, what `how` made of the value it changed, `None` without the key |
| `change_all!(how: (&K, &mut V) -> ())` | nothing. Changes every value |
| `value!(at: int)` | `&mut V` of the value at a place that `find` gave |
| `remove!(key: &K)` | `Option(V)`, the removed value |
| `reserve!(more: int)` | nothing. Makes room for so many more keys |
| `retain!(fits: (&K, &V) -> bool)`, `clear!()` | nothing. Drops what doesn't fit, or everything |
| `map(to: (&K, &V) -> W)` | `Map(K, W)` with the same keys |
| `keys()`, `values()` | `&List(K)` and `&List(V)`, in the same order |
| `pairs()` | keys with values, in order: `for (key, value) in ages.pairs()` |
| `pairs().list()` | `List((K, V))`, copies of both, in order |

To sort by count, then by word, `use std.sort` and write `counts.pairs().list().sorted_on((one) { (word, n) := one, (-n, word) })`.

## Set

| Function of `Set(T)` | Gives |
|---|---|
| `new()`, `from(&items)`, `len()`, `has(item)`, `items()` | as for a map |
| `list()` | the items as a list of their own |
| `push!(item)` | whether it was new |
| `intern!(item)` | adds it if new, and returns its position in `items()` |
| `remove!(item)` | whether it was there |
| `reserve!(more)` | nothing, as for a map |
| `union(&other)`, `intersection(&other)`, `difference(&other)` | a new set |
| `symmetric_difference(&other)` | a new set of what only one of the two has |
| `is_subset(&other)`, `is_disjoint(&other)` | `bool` |
| `extend!`, `retain!`, `clear!` | as for a map |

Two maps, or two sets, are equal when they have the same content, in any order.

## Changing a value
A function cannot give an `Option(&mut V)`: a `&mut` is never inside another value, see [references](../../language/references.md). So there are these ways:

| To | Write |
|---|---|
| change it if it is there | `m.change!(&key, (v) { v.push!(1) }) is Some(_)` |
| add it if it is not, and change it | `m.entry!(key, 0) += 1`, or `entry_with!` when making it costs |
| do more around it: `return`, `break`, set names | `if m.find(&key) is Some(at) { v := m.value!(at), .. }` |
| change or drop while going through | `change_all!`, `retain!` |

A function written in place cannot change the names around it, so `change!` gives back what it returns: `last := queues.change!(&name, (q) { q.pop!() })`.

## Grouping
`maps.group(&items, key)` returns a `Map(K, List(T))`, with each item listed under what `key` returns for it.

## Example

```test
use std.maps
use std.strings

test "keys and values" {
    mut ages: maps.Map(str, int) = maps.Map.new()
    ages.set!("ann", 31)
    ages.set!("bob", 25)
    ages.len() == 2
    ages.has(&"ann")
    ages.get(&"ann") == Some(31)
    ages.get(&"eve") == None
    ages.find(&"bob") == Some(1)
    ages.remove!(&"ann") == Some(31)
    ages.str() == "{ages}"
    ages.clear!()
    ages.len() == 0
}
test "count words" {
    mut counts: maps.Map(str, int) = maps.Map.new()
    for word in "a b a".words() { counts.entry!(word, 0) += 1 }
    counts.keys() == ["a", "b"]
    counts.values() == [2, 1]
    counts.pairs().list() == [("a", 2), ("b", 1)]
    mut text := ""
    for (word, n) in counts.pairs() { text = "{text}{word}{n} " }
    text == "a2 b1 "
}
test "whole maps" {
    mut sizes := maps.Map.from(&[("s", 1), ("m", 2)])
    sizes.extend!(&maps.Map.from(&[("m", 3), ("l", 4)]))
    sizes == maps.Map.from(&[("l", 4), ("m", 3), ("s", 1)])
    sizes.retain!((_size, n) { n > 1 })
    sizes.map((size, n) { "{n}{size}" }).values() == ["3m", "4l"]
    sizes.pairs().list() == [("m", 3), ("l", 4)]
    maps.group(&[1, 2, 3], (n) { n % 2 }).get(&1) == Some([1, 3])
}
test "changing what is there" {
    mut queues: maps.Map(str, List(int)) = maps.Map.new()
    queues.entry_with!("ann", () -> List(int) { [] }).push!(1)
    queues.change!("ann", (q) { q.pop!() }) == Some(Some(1))
    queues.change!("bob", (q) { q.pop!() }) == None
    queues.change_all!((name, q) { q.push!(name.len()) })
    if queues.find("ann") is Some(at) { queues.value!(at).push!(4) }
    queues.pair("ann") == Some((&"ann", &[3, 4]))
    queues.reserve!(100)
    mut seen: maps.Set(int) = maps.Set.new()
    seen.reserve!(10)
    seen.len() == 0 and queues.len() == 1
}
test "sets" {
    mut seen: maps.Set(str) = maps.Set.new()
    seen.push!("a")
    not seen.push!("a")
    seen.len() == 1
    seen.intern!("b") == 1
    seen.intern!("a") == 0
    seen.items() == ["a", "b"]
    seen.remove!(&"a")
    not seen.has(&"a")
}
test "sets together" {
    (one, other) := (maps.Set.from(&[1, 2]), maps.Set.from(&[2, 3]))
    one.union(&other) == maps.Set.from(&[1, 2, 3])
    one.intersection(&other) == maps.Set.from(&[2])
    one.difference(&other) == maps.Set.from(&[1])
    maps.Set.from(&[2, 1, 2]).items() == [2, 1]
    maps.Set.from(&[2, 1]) == one
    not one.is_subset(&other)
    maps.Set.from(&[2]).is_subset(&one)
    one.symmetric_difference(&other) == maps.Set.from(&[1, 3])
    one.symmetric_difference(&other).items() == [1, 3]
    one.is_disjoint(&maps.Set.from(&[3, 4])) and not one.is_disjoint(&other)
}
```
