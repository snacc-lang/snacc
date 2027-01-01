# Fuzzing

`snacc test --fuzz TIME` searches for values that a test does not hold for. It takes the tests that you have: each [`testing.counterexample`](testing.md#random-values) in them is a property that it searches, instead of the 200 values of a normal run.

```
use std.strings
use std.testing

// Whether a line can be run.
runs := (line: &str) -> bool {
    line.strip_prefix("set ") is Some(rest) => rest != "mode=raw"
    True
}

test "every line runs" {
    testing.counterexample((line: &str) { runs(line) }) == None
}
```

`snacc test` passes, since nobody writes `set mode=raw` by chance. The search has it in less than a second:

```sh
$ snacc test --fuzz 1m
✗ main.sn: every line runs
  main.sn:11:5: assertion failed
    11 |     testing.counterexample((line: &str) { runs(line) }) == None
       |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    testing.counterexample((line: &str) { runs(line) }) is Some("set mode=raw")
    to try it in every run: cases = ["set mode=raw"]

✗ 1 failed, 0 passed
```

## Keep what was found

Copy the last line into the test:

```
use std.testing

test "every line runs" {
    testing.counterexample((line: &str) { line.len() < 50 }, cases = ["set mode=raw"]) == None
}
```

`cases` are tried first, in every run. The search also starts from them, so one good example of each format helps a lot: a parser that never saw a valid file has to find out by itself what one looks like.

## How it searches

- The program is built so that it knows which places a value came to: lines, arms, and the right sides of `and` and `or`, in your code and in the library. A value that comes to a new place, or to one more often than any before, is kept and changed further. Other builds have none of this.
- It changes the choices that a value is made of, not bytes. So a list stays a list, and a record or a variant of your own works like a `str`.
- Texts and numbers that stand in the lines that ran are put into the values. That is how it finds a magic word at the start of a file.
- One value in 16 comes by chance alone.
- A property that fails is not searched further. The value is made as simple as possible first.

## What fails

| What | Is a failure |
|---|---|
| the property is false | yes, unless the test says that it is |
| a panic, or anything else that ends the process | yes. Each search runs in a process of its own, so the others go on |
| a value that takes more than 2 seconds, or `--timeout` if that is less | yes |
| more than 1 GB of memory, or [half of what is left](#memory) if that is less | yes, except on macOS, which has no such limit |

A test first runs as always. When that fails, its properties are not searched.

## Options

| Option | Does |
|---|---|
| `--fuzz TIME` | how long to search, for all properties together: `30s`, `10m`. Each has one turn at least |
| `--corpus DIR` | goes on with the values in this directory, and keeps them there at the end |
| `--only NAME` | searches the tests whose name contains that |
| `--jobs COUNT` | how many processes search at once, one for each core by default. Fewer run where [memory](#memory) is short |

Ctrl-C ends the search early: what was found is said and kept, as at the end of its time.

Nothing is written without `--corpus`. The directory has a text file for each property, `FILE/NAME.NUMBER`, with a line of numbers for each value. They are the choices of a value, so they stop making sense when its type changes. For values that matter, use `cases`.

## Memory

All searches together stay below the memory that is left when they begin: that of the machine, or of a cgroup such as a container if it has less. Each has 1 GB where there is enough, and 256 MB at least. Where that is too much for one on each core, fewer run at once, and the command says so:

```sh
$ snacc test --fuzz 1h
27 of 64 searches at once, each with 268 MB of memory at most
```

A value that fails for want of memory is tried again with nothing beside it, and up to 1 GB. When it holds then, it is no failure, and the search goes on with fewer processes that have twice as much. On macOS nothing says how much is left, so `--jobs` is the only limit there.

A search keeps the values that came to new places, the shortest first, up to a 64th of its memory.

## What makes a good property

- **Reading never panics.** Call the parser, ignore the result, return `True`.
- **There and back.** What was read, written and read again is the same.
- **Two ways agree.** A fast function and a simple one give the same.

Keep the function quick and without randomness of its own. The same value has to do the same again, or what was found cannot be made simpler.
