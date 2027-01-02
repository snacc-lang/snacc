# std.bench

Use `std.bench` to measure how long functions take, and whether a change made them faster. A benchmark is a normal program:

```
use std.bench
use std.lists
use std.sort
use std.strings

main := (sys: System) -> int {
    mut numbers: List(int) = []
    for i in 0..1000 { numbers.push((i * 7919) % 1009) }
    text := "one two three".repeat(50)
    bench.run(&sys, &[
        bench.Case("sort", () { bench.keep(numbers.sorted()) })
        bench.Case("words", () { bench.keep(text.words()) })
    ])
}
```
```sh
name      time  spread  change
sort   72.4 µs   ±1.2%    same
words  9.81 µs   ±0.9%  -12.4%
```

`snacc bench PATH` runs it and compares with the last run, so you need no file or option to see whether a change helped. What follows the path goes to `std.bench`. Times are stored in `~/.cache/snacc/bench`, under the path of the program.

**Pass every result to `bench.keep(value)`.** Without it the compiler sees that nobody wants the result and removes the work.

## Options

| Option | Does |
|---|---|
| `NAME` | measures only those whose name contains this |
| `--time 500` | measures each one for that many milliseconds |
| `--save FILE` | writes the times to a file |
| `--against FILE` | compares with saved times |
| `--keep FILE` | compares with that file if it exists, then writes the times to it, instead of the ones that `snacc bench` keeps |
| `--json` | one object per line, in picoseconds, with `before` and `real` when there is an earlier time |

## Reading the numbers

- `time` is the median of many samples.
- `spread` is how far a sample is from it, also as a median, so a few slow samples do not matter.
- A change counts when it is more than three times the spread and at least 1%.
- Compare runs from the same machine with nothing else running. A busy one makes everything slower, and the numbers cannot tell.

`bench.measure(&sys.clock, &case, nanoseconds)` returns the `bench.Sample` of one case, with `time` and `spread` in picoseconds.

## Example

```
use std.bench
use std.time

main := (sys: System) {
    one := bench.Case("add", () { bench.keep(sys.cores() + 1) })
    got := bench.measure(&sys.clock, &one, 5 * time.millisecond)
    sys.stdout.print("{got.time > 0} {got.spread >= 0}")
    sys.stdout.print("{bench.run(&sys, &[]) > 0}")
}
```
```output
True True
error: nothing to measure
True
```
