# std.lists

Adds `map`, `filter`, `sum` and more to `List(T)`. What every list has without `use` is in [core](../core.md). For anything without a function here, write a `for`.

## Functions
`snacc doc lists` shows them. Some make a new list and leave this one as it is, such as `map`, `filter`, `slice` and `reversed`. Some give one answer, such as `find`, `sum` and `min`. And some change the list where it stands, such as `insert`, `remove`, `retain` and `reverse`.

## Chains
`all.map(..).filter(..).sum()` compiles to one loop with no lists in between, when you couldn't tell the difference.

A [range](ranges.md) can begin a chain too.

- A **step** is a function that walks `self` in one `for` and pushes to the new list that it returns, like `map` and `filter`.
- An **end** is one that walks `self` in one `for` and uses it for nothing else, like `sum`, `count`, `any`, `all`, `fold`, or a step.

Your own functions count the same as those of `std`. A chain still builds a list:

- between two steps that can each be observed: they write output, can panic (`+` can overflow, `/` and indexing can fail), or call something other than the function written there;
- before a step that can be observed, when the end may stop early;
- when the items own memory and are not strings, as lists and maps do, or have a `drop`;
- when the end changes what it gets through `&mut`;
- when what the end gives, or a name that it has over the rounds, points at an item, as in `.map((n) { "{n}!" }).map((s) { s.view(0, 1) })`;
- when a function is stored in a name instead of written at the call.

An `int` that the end adds up, as `sum` does, doesn't count as observable: if it overflows, the steps still run over the remaining items first, and then you get the panic.

When every step returns one item per item, as `map` does, the final list is allocated at full size once. `snacc profile memory` shows the lists that remain.

## Packed lists
`lists.Packed(T)` keeps or stores a list in a fraction of the memory. It works for plain data: integers, variants, and tuples and records of them. Anything else panics, and so do items whose size is no multiple of 8 bytes, such as `u8`, which are compact already. A type that is or holds one with a `drop` does not compile, since unpacking would make a second one of each. You read it back as a whole list.

`Packed.from(&items)` packs a list, `p.list()` gives it again, and `p.len()` says how many it has.

## Example

```test
use std.lists

test "make another list" {
    List.generate(3, (i) { i * i }) == [0, 1, 4]
    [1, 2, 3].map((n) { n * 2 }) == [2, 4, 6]
    [1, 2, 3].filter((n) { n > 1 }) == [2, 3]
    [1, 2, 3].partition((n) { n > 1 }) == ([2, 3], [1])
    ["1", "x"].filter_map((text) { int.parse(text) }) == [1]
    [1, 2].flat_map((n) { [n.copy(), 0] }) == [1, 0, 2, 0]
    [1, 2].concat(&[3]) == [1, 2, 3]
    lists.flatten(&[[1], [], [2, 3]]) == [1, 2, 3]
    [1, 2, 3].reversed() == [3, 2, 1]
}
test "ask" {
    [1, 2].any((n) { n > 1 })
    not [1, 2].all((n) { n > 1 })
    [5, 6, 6].find((n) { n == 6 }) == Some(1)
    [5, 6, 6].find_last((n) { n == 6 }) == Some(2)
    [5, 6, 6].count((n) { n == 6 }) == 2
    [5, 6].has(&6)
}
test "one value" {
    [1, 2, 3].fold(10, (sum, n) { sum + n }) == 16
    [1, 2, 3].sum() == 6
    ["aa", "b"].sum_on((text) { text.len() }) == 3
    [2, 1, 3].min() == Some(1)
    [2, 1, 3].max() == Some(3)
    ["aa", "b"].min_on((text) { text.len() }) == Some("b")
    ["aa", "b"].max_on((text) { text.len() }) == Some("aa")
}
test "parts" {
    xs := [1, 2, 3, 4, 5]
    xs.first() == Some(1)
    xs.last() == Some(5)
    xs.slice(1, 3) == [2, 3]
    xs.take(2) == [1, 2]
    xs.skip(3) == [4, 5]
    xs.take_while((n) { n < 3 }) == [1, 2]
    xs.skip_while((n) { n < 3 }) == [3, 4, 5]
    xs.chunks(2) == [[1, 2], [3, 4], [5]]
    xs.windows(4) == [[1, 2, 3, 4], [2, 3, 4, 5]]
}
test "loops" {
    mut text := ""
    for (i, name) in ["a", "b"].enumerate() { text = "{text}{i}{name} " }
    for (name, n) in ["a", "b"].zip(&[7, 8]) { text = "{text}{name}{n} " }
    text == "0a 1b a7 b8 "
}
test "change in place" {
    mut xs := [1, 2, 2, 3]
    xs.dedup()
    xs == [1, 2, 3]
    xs.insert(0, 9)
    xs.remove(1) == 1
    xs == [9, 2, 3]
    xs.reverse()
    xs.retain((n) { n > 2 })
    xs == [3, 9]
    xs.extend(&[4])
    xs == [3, 9, 4]
    xs.clear()
    xs == []
}
test "take out without moving the rest" {
    mut xs := ["a", "b", "c", "d"]
    xs.swap_remove(1) == "b"
    xs == ["a", "d", "c"]
    xs.swap_remove(2) == "c"
    xs == ["a", "d"]
}
test "packed" {
    points := [(x = 1, y = 2), (x = 3, y = 4)]
    p := lists.Packed.from(&points)
    p.len() == 2
    p.list() == points
}
test "a part of a string is added to bytes" {
    mut out: List(u8) = []
    out.push_slice("hello", 1, 4)
    str.from(&out) == "ell"
}
```
