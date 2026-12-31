# std.lists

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
