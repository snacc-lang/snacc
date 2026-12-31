# std.lists

What `std` adds to `List(T)`. What every list has is in the [library](../core.md).

## std.lists
What it has no function for is a `for`.

| Function | Needs | Gives |
|---|---|---|
| `List.generate(count: int, by: (int) -> T)` | nothing | `List(T)`, what `by` gives for each number from 0 on: `List.generate(3, (i) { i * i })` |
| `map(to: (&T) -> U)` | nothing | `List(U)`, one for each |
| `filter_map(to: (&T) -> Option(U))` | nothing | `List(U)`, without the ones that gave nothing |
| `flat_map(to: (&T) -> List(U))` | nothing | `List(U)`, all that came in one list |
| `fold(start: A, with: (A, &T) -> A)` | nothing | `A`, one value out of all |
| `filter(fits: (&T) -> bool)` | nothing | `List(T)`, copies of those that fit |
| `partition(fits)` | nothing | `(List(T), List(T))`, copies of those that fit and of the others |
| `any(fits)`, `all(fits)` | nothing | `bool` |
| `count(fits)` | nothing | `int` |
| `find(fits)`, `find_last(fits)` | nothing | `Option(int)`, where the first one stands, or the last |
| `first()`, `last()` | nothing | `Option(&T)` |
| `min()`, `max()` | `T: Ord` | `Option(&T)`, the first of them when there are several |
| `sum()` | `T: Number` | `T` |
| `sum_on(key: (&T) -> N)` | `N: Number` | `N`, the sum of the keys |
| `slice(from: int, to: int)` | nothing | `List(T)`, copies up to, not including, `to`. Both have to be in the list, in this order |
| `take(count: int)`, `skip(count: int)` | nothing | `List(T)`, copies of the first so many, or of all but those |
| `take_while(fits)`, `skip_while(fits)` | nothing | `List(T)`, up to the first that does not fit, or from there on |
| `chunks(size: int)`, `windows(size: int)` | a size from 1 on | `List(List(T))`, pieces one behind the other, or every row of so many |
| `enumerate()` | nothing | each with its place: `for (i, item) in all.enumerate()` |
| `zip(other: &List(U))` | nothing | both at once: `for (a, b) in one.zip(&other)`, up to the end of the shorter one |
| `insert!(at: int, item: T)`, `remove!(at: int)` | a place that is there | nothing; the item, and all behind it move |
| `swap_remove!(at: int)` | a place that is there | the item. The last one takes its place |
| `reverse!()`, `reversed()` | nothing | nothing; a copy the other way round |
| `clear!()` | nothing | nothing |
| `retain!(fits)` | nothing | nothing. Drops what does not fit |
| `dedup!()` | `T: Eq` | nothing. Drops every item that is equal to the one before it |

## Chains
`all.map(..).filter(..).sum()` is written as one loop, without the lists in between, when nothing shows the difference. A step is any function that walks `self` in one `for` and pushes to the new list that it gives, like `map` and `filter`. An end is one that walks `self` in one `for` and uses it for nothing else, like `sum`, `count`, `any`, `all`, `fold`, or a step itself. Yours count like those of `std`. A chain keeps a list:

- between two steps that can each show something: by output, by a panic (`+` can overflow, `/` and an index can fail), or by a call that is not the function written there. An `int` that is added up at the end, as `sum` does, does not count: when it overflows, the steps run over the rest of the items first, as they would have, and then it is told;
- in front of a step that can show something when the end may stop early;
- where the items own memory and are not strings, as lists and maps do, or have a `drop!`;
- where the end changes what it is given by `&mut`;
- where a function is kept in a name instead of written at the call.

When every step gives an item for each item, as `map` does, the list at the end gets its room at once. `snacc profile memory` shows the lists that are left.

`Packed(T)` is a list that is kept or stored in a fraction of its memory, for plain records: integers, variants, and tuples and records of them. Anything else panics, and so does a list of a smaller integer than `int`, which is small already. It is read as a whole.

| | |
|---|---|
| `Packed.of(items: &List(T))` | packs it |
| `p.list()` | the `List(T)` again |
| `p.len()` | how many items it has |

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
    xs.dedup!()
    xs == [1, 2, 3]
    xs.insert!(0, 9)
    xs.remove!(1) == 1
    xs == [9, 2, 3]
    xs.reverse!()
    xs.retain!((n) { n > 2 })
    xs == [3, 9]
    xs.extend!(&[4])
    xs == [3, 9, 4]
    xs.clear!()
    xs == []
}
test "take out without moving the rest" {
    mut xs := ["a", "b", "c", "d"]
    xs.swap_remove!(1) == "b"
    xs == ["a", "d", "c"]
    xs.swap_remove!(2) == "c"
    xs == ["a", "d"]
}
test "packed" {
    points := [(x = 1, y = 2), (x = 3, y = 4)]
    p := lists.Packed.of(&points)
    p.len() == 2
    p.list() == points
}
test "a part of a string is added to bytes" {
    mut out: List(u8) = []
    out.push_slice!("hello", 1, 4)
    str.from(&out) == "ell"
}
```
