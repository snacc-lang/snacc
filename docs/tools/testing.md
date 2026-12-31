# Tests

Write a `test` next to the code it checks, and run them all with `snacc test`.

```
twice := (n: int) -> int { n * 2 }

test "twice doubles" {
    xs := [1, 2]
    twice(xs[1]) == 4
    xs.len() == 2
}
```

- `test` starts an item of a file, never one inside a type or block.
- Its name is a plain string without `{ }` parts, and unique in its file.
- It sees everything in its file, private names too. It has no value.
- Every build reads and checks tests, but they are only compiled into a program when you ask to run them.

## Assertions

**In a test, a line that is a `bool` is an assertion: it has to be `True`.** This also holds for the lines of `if`, `for` and `while` blocks in the test, however deep. It does not hold in a function or a `match` arm written inside a test. There, and for every other type, an unused value is an error: `block.line.unused`.

A test has no `return`, since there is no function to return from. A `?` that meets `None` or `Err` ends the test as failed, and the run says what it met.

A test also fails when it panics or ends the process itself. The panic message is shown.

## Running

`snacc test` runs each test in its own process, as many at once as you have cores. Each failure shows its file, name and reason, in file order with `main.sn` first. The exit code is 1 on failure, else 0.

| Option | Does |
|---|---|
| `--only size` | runs tests whose name contains that |
| `--timeout 5` | stops a test after that many seconds, 60 by default |
| `--jobs 1` | how many run at once |
| `--secrets` | shows that no [secret](secrets.md) of a test changes what runs |
| `--guard` | checks what they do with [memory](../language/raw.md#--guard), and that each gives back what it took |

`snacc build --tests` makes a program that runs them one after another without a time limit, and counts them in its last line. The output below is from that program. `snacc test` reports the same failures in its own layout.

## Coverage

`snacc test --coverage` shows which parts of your program the tests ran:

```sh
$ snacc test --coverage
✓ 1 passed

    lines       arms  file     never ran
83.3% 5/6  50.0% 3/6  main.sn  1:38, 4:33, 7:63, 10
```

| Column | Counts |
|---|---|
| lines | lines of a block that do something. A line ran when anything on it did |
| arms | what follows `=>` or `else`, the bodies of `if` and `else`, and the value after the last arm |
| never ran | lines that never ran, and `line:column` for parts of a line that did |

- Only your program's files count: not the library, packages, tests or what is computed at compile time. So a function that only a constant calls never ran, like one nobody calls.
- A generic function counts once, whatever its types.
- A loop is no arm: a body on its own line shows as a line that never ran.
- A failed test ends before reporting, so what only failed tests ran is not counted. Neither is what a program started by a test runs.
- Threads lose nothing, since each place is either reached or not. A measured test takes about a quarter longer.

`--lcov FILE` writes the same in `lcov` format, which editors and CI services read, with arms as branches and counts of 0 or 1. It does not need `--coverage`, which prints the table with at most three lines of places per file. `--json` has all of them, one object per file. Builds without these options are unchanged.

## When an assertion fails

This test
```
test "size" {
    xs := [1, 2]
    xs.len() == 3
}
```
fails, and its run says
```tests
failed: main.sn "size"
main.sn:3:5: assertion failed
  3 |     xs.len() == 3
    |     ^^^^^^^^^^^^^
  xs.len() is 2
0 passed, 1 failed
```

| Assertion | Also shows |
|---|---|
| `a == b`, `!=`, `<`, `<=`, `>`, `>=` | both sides |
| `a and b` | which side fails, and what that side shows |
| `not x` | what `x` would show as a passing assertion, negated: the sides, the value, or that it is `True` |
| `x is pattern` | what `x` is |
| anything else | nothing more |

A `?` with no value shows what was there, like `half(3) is Err("3 is odd")`. A side is left out when the source already says it, like `3` or `[1, 2]`.

## Random values

`testing.counterexample` tries a function that should hold for every value, and returns the simplest value for which it does not, or `None`:

```
use std.testing
use std.strings

test "joined and split again" {
    testing.counterexample((words: &List(str)) { words.join(",").split(",") == words }) == None
}
```
fails, since an empty list comes back as `[""]`, and its run says
```tests
failed: main.sn "joined and split again"
main.sn:5:5: assertion failed
  5 |     testing.counterexample((words: &List(str)) { words.join(",").split(",") == words }) == None
    |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  testing.counterexample((words: &List(str)) { words.join(",").split(",") == words }) is Some([])
0 passed, 1 failed
```

- Values have the parameter type: numbers (including the minimum and maximum), `f64` with infinity and NaN, `bool`, `str`, lists, `Rc`, tuples, records and variants of these. Several values come as a tuple, `(it: &(int, str))`.
- Build a type with private fields in the function, from its parts.
- `tries = 200` says how many values, and `seed = 0` which. The same seed gives the same values, so a test does not fail only on some days.
- A panic ends the test, and first says for which value: `counterexample: the program ended while trying 45`. That value is as drawn, not simplified.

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
