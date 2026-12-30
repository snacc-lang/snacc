# Tests

A test stands in the file of what it tests.

```
twice := (n: int) -> int { n * 2 }

test "twice doubles" {
    xs := [1, 2]
    twice(xs[1]) == 4
    xs.len() == 2
}
```

`test` starts an item of a file, never one inside a type or a block. Its name is a plain string without `{ }` parts, and no two tests of a file have the same. It sees everything of its file, private names too. It has no value.

A test is read and checked in every build and adds nothing to the program. It is written and run only when asked for.

## Assertions
In a test, **a line that is a `bool` is an assertion: it has to be `True`**. That holds for the lines of the test itself and of the blocks of `if`, `for` and `while` lines in it, however deep. A line of a function or of a block of arms written in a test is not one. Anywhere else, and for every other type, an unused value stays refused as `block.line.unused`.

There is no `return` in a test, since there is no function to return from. A `?` that meets a `None` or an `Err` ends the test, which failed then, and its run says what it met.

## Running
`snacc test` runs each test in a process of its own, as many at once as there are cores. Each one that failed says its file and name and then why, in the order of the files with `main.sn` first, and the exit code is 1. When all hold it is 0.

| Option | Does |
|---|---|
| `--only size` | runs those whose name contains that |
| `--timeout 5` | stops a test after so many seconds, 60 without it |
| `--jobs 1` | runs so many at once |

`snacc build --tests` makes a program that runs them one after the other, without a time limit, and counts them in its last line. What follows is what it says.

A test fails when an assertion does not hold, when a `?` in it meets a failure, when it panics, and when it ends the process itself. What a panic says is passed on.

## An assertion that does not hold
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

| Assertion | Also says |
|---|---|
| `a == b`, `!=`, `<`, `<=`, `>`, `>=` | what each side is |
| `a and b` | which side does not hold, and what that side says by itself |
| `not x` | what `x` says as an assertion that holds, turned around: the sides, the value, or that it is `True` |
| `x is pattern` | what `x` is |
| anything else | nothing more |

A `?` that has no value to go on with says that, and what stood there: `half(3) is Err("3 is odd")`.

A side is left out when its source already says it, as `3` or `[1, 2]`.

## How values are shown
A value is written the way a program writes it. A type with a `str` function of its own says what that gives.

| Type | Shown as |
|---|---|
| an integer | the number |
| `str` | `"a\n"`, with escapes |
| `List`, `Rc` | `[1, 2]`, and what is shared |
| tuple | `(1, "a")`, `(x = 1, y = 2)` |
| record | `Point(x = 1, y = 2)` |
| variant | `None`, `Some(3)`, `Circle(radius = 2)` |
| function | its type, `(int) -> int` |
