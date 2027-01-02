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

A test also fails when it panics or ends the process itself. [What a failed test says](testing/failures.md) shows each kind of failure. A panic that should happen is a value like any other: [`testing.panics`](../library/testing.md#panics) gives its code.

## Running

`snacc test` runs each test in its own process, as many at once as you have cores. Each failure shows its file, name and reason, in file order with `main.sn` first. The exit code is 1 on failure, else 0.

| Option | Does |
|---|---|
| `--only size` | runs tests whose name contains that; with `--exact`, the one with that name |
| `--skip size` | leaves those out. It can stand several times, also beside `--only` |
| `--shard 1/4` | runs the first of four parts of the tests, for machines that divide a run |
| `--accept` | writes the [expected texts](#expected-texts-in-files) |
| `--timeout 5` | stops a test after that many seconds, however busy the machine is |
| `--jobs 1` | how many run at once |
| `--fuzz 1m` | searches that long for [values that fail](fuzzing.md) |
| `--secrets` | shows that no [secret](secrets.md) of a test changes what runs |
| `--guard` | checks what they do with [memory](../language/raw.md#--guard), and that each gives back what it took |

Without `--timeout`, a test is stopped when it has used a minute of CPU time, or when it waits and has used next to none for a minute. So it does not fail because other programs take the processor. A test that has to wait longer needs `--timeout`.

`snacc build --tests` makes a program that runs them one after another without a time limit, and counts them in its last line. It reports the same failures, without the colours and the layout of `snacc test`.

A name that no test has is an error for `--only` and `--skip`. `--json` writes an object for each test and `--junit FILE` a report for CI. A test that was skipped has the reason there too.

## Expected texts in files

A long text that a test expects can stand in a file beside the source. The assertion compares with `use "path"`, which is the [text of that file](../language/modules.md):

```parts
test "the help" {
    help(80) == use "expected/help.txt"
}
```

`snacc test --accept` writes what the test gives now into the file. Read what changed before you commit it. It writes only for tests that pass otherwise, and says which files changed:

```sh
$ snacc test --accept
✓ accepted expected/help.txt
✓ 1 passed
```

- A file that is missing is an [error](testing/failures.md#expected-texts) that names this command, never a test that passes.
- The file has to be the right side of an assertion that is a line of its own, and its path a plain string. So each text has its own line, and a loop over names of files is none.
- When two tests expect the same file, they have to give the same text.
- A file that no `use` leads to is not part of the program, so its tests do not run: `not used, so not tested: probe.sn`. A `use` only for the tests of a file is fine.
- A file in a directory called `expected` that no `use` names is listed below the tests: `no test expects: expected/old.txt`. Delete it.
- The text is compared byte for byte. If git changes line ends on Windows, turn that off for these files with `expected/* -text` in `.gitattributes`.

## Tests for some systems

`@testing.Only` in front of a test names the systems it is for. Elsewhere it is still checked, but does not run:

```
use std.testing

@testing.Only([.Linux, .Macos])
test "a path begins at the root" { "/tmp"[0] == '/' }
```

The run on Windows says `skipped main.sn: a path begins at the root, only for Linux, macOS`, and counts it: `✓ 12 passed, 1 skipped`. `--list` shows the reason too.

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
✗ main.sn: joined and split again
  main.sn:5:5: assertion failed
    5 |     testing.counterexample((words: &List(str)) { words.join(",").split(",") == words }) == None
      |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    testing.counterexample((words: &List(str)) { words.join(",").split(",") == words }) is Some([])

✗ 1 failed, 0 passed
```

- The function takes its value by reference, as `(n: &int) { n < 30 }` does.
- Values have the parameter type: numbers (including the minimum and maximum), `f64` with infinity and NaN, `bool`, `str`, lists, `Rc`, tuples, records and variants of these. Several values come as a tuple, `(it: &(int, str))`.
- Build a type with private fields in the function, from its parts.
- `tries = 200` says how many values, and `seed = 0` which. The same seed gives the same values, so a test does not fail only on some days.
- `cases = [[""], ["a", ","]]` are tried before those by chance.
- [`snacc test --fuzz 1m`](fuzzing.md) searches for longer, guided by which code each value reaches.
- A panic ends the test, and first says for which value: `counterexample: the program ended while trying 37`. That value is as drawn, not simplified.

