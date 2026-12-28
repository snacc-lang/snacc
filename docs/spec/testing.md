# Tests

A test stands in the file of what it tests.

```
_twice = (n: Int) -> Int { n * 2 }

test "twice doubles" {
    xs = [1, 2]
    _twice(xs[1]) == 4
    xs.size() == 2
}
```

`test` starts an item of a file, never one inside a type or a block. Its name is a plain text without `{ }` parts, and no two tests of a file have the same. It sees everything of its file, private names too. It has no value.

A test is read and checked in every build and adds nothing to the program. It is written and run only when asked for.

## Claims
In a test, **a line that is a `Bool` is a claim: it has to be `True`**. That holds for the lines of the test itself and of the blocks of `if`, `for` and `while` lines in it, however deep. A line of a function or of a block of arms written in a test is not one. Anywhere else, and for every other type, an unused value stays refused as `line.unused`.

There is no `return` in a test, since there is no function to return from, and `?` is refused, since there is nobody to pass the failure to.

## Running
Each test runs in a process of its own, one after the other: the tests of `main.sn` first, then those of the other files. When all hold, one line says how many passed and failed, and the exit code is 0. Each test that failed says its file and name and then why, and the exit code is 1. A text given to the run picks the tests whose name contains it.

A test fails when a claim does not hold, when it stops, and when it ends the process itself. What a stop says is passed on.

## A claim that does not hold
This test
```
test "size" {
    xs = [1, 2]
    xs.size() == 3
}
```
fails, and its run says
```tests
failed: main.sn "size"
main.sn:3:5: this does not hold
  3 |     xs.size() == 3
    |     ^^^^^^^^^^^^^^
  xs.size() is 2
0 passed, 1 failed
```

| Claim | Also says |
|---|---|
| `a == b`, `!=`, `<`, `<=`, `>`, `>=` | what each side is |
| `a and b` | which side does not hold, and what that side says by itself |
| `not x` | what `x` says as a claim that holds, turned around: the sides, the value, or that it is `True` |
| `x is pattern` | what `x` is |
| anything else | nothing more |

A side is left out when its source already says it, as `3` or `[1, 2]`, and when not all of it can be shown.

## How values are shown
A value is written the way a program writes it. A type with a `text` function of its own says what that gives.

| Type | Shown as |
|---|---|
| `Int`, `Byte` | the number |
| `Text` | `"a\n"`, with escapes |
| `List`, `Shared` | `[1, 2]`, and what is shared |
| group | `(1, "a")`, `(x = 1, y = 2)` |
| record | `Point(x = 1, y = 2)` |
| alternative | `None`, `Some(3)`, `Circle(radius = 2)` |
| function, `any` without `text` | cannot be shown, nor can what holds one |
