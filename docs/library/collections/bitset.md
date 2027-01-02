# std.bitset

`bitset.BitSet` is a set of non-negative integers, stored as bits. It takes as many bits as the largest number needs, so use it when your numbers are small.

Its methods have the names of those of [`maps.Set`](maps.md), and what goes by order in a [`TreeSet`](btree.md) is here too: the numbers come smallest first, and there are `first`, `last`, `ceil` and `floor`. `snacc doc bitset` shows them.

## Example

```test
use std.bitset

test "small numbers" {
    mut set := bitset.BitSet.from(&[1, 70])
    set.add_new(3) and not set.add_new(3)
    set.len() == 3 and set.has(70) and set.ceil(4) == Some(70) and set.floor(69) == Some(3)
    set.list() == [1, 3, 70] and set.remove(70)
    mut sum := 0
    for n in set.items() { sum += n }
    sum == 4
    set.extend(&bitset.BitSet.from(&[2, 90]))
    set.retain((n) { n % 2 == 0 })
    set.list() == [2, 90]
    set.clear()
    set.len() == 0
}
test "sets" {
    mut a: bitset.BitSet = bitset.BitSet.new()
    for n in [1, 2] { a.add(n) }
    b := bitset.BitSet.from(&[2, 3])
    a.union(&b).list() == [1, 2, 3] and a.intersection(&b).list() == [2]
    a.difference(&b).list() == [1] and not a.is_subset(&b)
    a.symmetric_difference(&b).list() == [1, 3] and not a.is_disjoint(&b)
}
```
