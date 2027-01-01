# std.bitset

`bitset.BitSet` is a set of non-negative integers, stored as bits. It takes as many bits as the largest number needs, so use it when your numbers are small.

It has the same methods as [`maps.Set`](maps.md): `new()`, `from(&items)`, `len()`, `has(n)`, `push(n)`, `remove(n)`, `clear()`, `retain`, `extend`, `union`, `intersection`, `difference`, `symmetric_difference`, `is_subset`, `is_disjoint` and `list()`, and of those of [`TreeSet`](btree.md) that go by order, `first` and `last`.

| Method | Gives |
|---|---|
| `items()` | the numbers one by one, smallest first |
| `list()` | the same as a list |
| `first()`, `last()` | the smallest and the largest number |
| `ceil(n)`, `floor(n)` | the smallest number from `n` on, the largest up to `n` |

## Example

```test
use std.bitset

test "small numbers" {
    mut set := bitset.BitSet.from(&[1, 70])
    set.push(3) and not set.push(3)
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
    for n in [1, 2] { _ = a.push(n) }
    b := bitset.BitSet.from(&[2, 3])
    a.union(&b).list() == [1, 2, 3] and a.intersection(&b).list() == [2]
    a.difference(&b).list() == [1] and not a.is_subset(&b)
    a.symmetric_difference(&b).list() == [1, 3] and not a.is_disjoint(&b)
}
```
