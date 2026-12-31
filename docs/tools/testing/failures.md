# What a failed test says

This test
```
test "size" {
    xs := [1, 2]
    xs.len() == 3
}
```
fails, and `snacc test` says
```tests
✗ main.sn: size
  main.sn:3:5: assertion failed
    3 |     xs.len() == 3
      |     ^^^^^^^^^^^^^
    xs.len() is 2

✗ 1 failed, 0 passed
```

| Assertion | Also shows |
|---|---|
| `a == b`, `!=`, `<`, `<=`, `>`, `>=` | both sides |
| `a and b` | which side fails, and what that side shows |
| `not x` | what `x` would show as a passing assertion, negated: the sides, the value, or that it is `True` |
| `x is pattern` | what `x` is |
| anything else | nothing more |

A `?` with no value shows what was there, like `half(3) is Err("3 is odd")`. A side is left out when the source already says it, like `3` or `[1, 2]`.

## In a loop

A failure in a `for` also shows the names that the loop gives, unless they are a side themselves. So a table says which row is wrong:

```
use std.lists
test "sums" {
    for (row, sum) in [([1, 2], 3), ([2, 2], 5)] { row.sum() == sum }
}
```
```tests
✗ main.sn: sums
  main.sn:3:52: assertion failed
    3 |     for (row, sum) in [([1, 2], 3), ([2, 2], 5)] { row.sum() == sum }
      |                                                    ^^^^^^^^^^^^^^^^
    row is [2, 2]
    row.sum() is 4
    sum is 5

✗ 1 failed, 0 passed
```

## Large values

When one of two values is longer than 80 characters, the failure says where they differ instead. A path goes through fields, items and keys as you would write it:

```
Order := (id: int, name: str, lines: List(int), paid: Option(str))
order := (last: int) -> Order { Order(7, "ada", [100, 200, 300, 400, 500, 600, 700, 800, last], Some("in cash, on the day")) }
test "orders" { order(900) == order(901) }
```
```tests
✗ main.sn: orders
  main.sn:3:17: assertion failed
    3 | test "orders" { order(900) == order(901) }
      |                 ^^^^^^^^^^^^^^^^^^^^^^^^
    .lines[8]: 900 and 901

✗ 1 failed, 0 passed
```

- It shows three differences at most, and counts the others.
- An item that only one of two lists has is `nothing` on the other side. What stands behind it is not reported, since it only moved.
- Maps and sets are compared by their keys, whatever the order.
- A type with its own `str` is compared by what that returns.
- Strings of several lines are shown as a diff, where `-` is the right side and `+` the left one. In other long strings the place is a byte, and the text around it is shown.

A long value with nothing to compare it with, as in `x is None`, is laid out over several lines, as [`layout.pretty`](../../library/terminal/layout.md#values) does.

## Expected texts

A text that is not that of its [file](../testing.md#expected-texts-in-files) is shown as a diff, where `+` is what the test gives now:

```sh
$ snacc test
✗ main.sn: the help
  main.sn:2:19: assertion failed
    2 | test "the help" { help(2) == use "expected/help.txt" }
      |                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    - expected/help.txt, + now
      usage: tea
    -   --cups 2
    +   --pots 2

✗ 1 failed, 0 passed

  next  snacc test --accept
```

And a file that is not there yet:

```sh
$ snacc test
main.sn:2:34: file not found: `expected/help.txt`, which `snacc test --accept` writes [use.file.unknown]
  2 | test "the help" { help(2) == use "expected/help.txt" }
    |                                  ^^^^^^^^^^^^^^^^^^^
```

## How values are shown

A value is written like in a program. A type with its own `str` function shows what that returns.

| Type | Shown as |
|---|---|
| an integer | the number |
| `str` | `"a\n"`, with escapes |
| `List`, `Rc` | `[1, 2]`, and the shared value |
| tuple | `(1, "a")`, `(x = 1, y = 2)` |
| record | `Point(x = 1, y = 2)` |
| variant | `None`, `Some(3)`, `Circle(radius = 2)` |
| function | its type, `(int) -> int` |
