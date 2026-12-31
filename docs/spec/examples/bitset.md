# std.bitset

```test
use std.bitset

test "small numbers" {
    mut set := bitset.BitSet.from(&[1, 70])
    set.push!(3) and not set.push!(3)
    set.len() == 3 and set.has(70) and set.next(4) == Some(70)
    set.list() == [1, 3, 70] and set.remove!(70)
    mut sum := 0
    for n in set.items() { sum += n }
    sum == 4
    set.clear!()
    set.len() == 0
}
test "sets" {
    mut a: bitset.BitSet = bitset.BitSet.new()
    for n in [1, 2] { _ = a.push!(n) }
    b := bitset.BitSet.from(&[2, 3])
    a.union(&b).list() == [1, 2, 3] and a.intersection(&b).list() == [2]
    a.difference(&b).list() == [1] and not a.is_subset(&b)
}
```
