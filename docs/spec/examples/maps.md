# std.maps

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
    counts.entries() == [("a", 2), ("b", 1)]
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
    maps.group(&[1, 2, 3], (n) { n % 2 }).get(&1) == Some([1, 3])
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
