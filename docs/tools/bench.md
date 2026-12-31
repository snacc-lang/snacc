# std.bench

`std.bench` says how long functions take, and whether a change made them faster. A program that measures is a program like any other:

```
use std.bench
use std.lists
use std.sort
use std.strings

main := (sys: System) -> int {
    mut numbers: List(int) = []
    for i in 0..1000 { numbers.push!((i * 7919) % 1009) }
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

`snacc bench PATH` runs such a program and compares with its last run, so the answer to "did that
change help" needs no file and no option. What stands behind the path goes to `std.bench`. The times
are kept with what is kept for you, `~/.cache/snacc/bench`, under the path of the program.

`bench.keep(value)` takes what a run worked out. Without it the compiler sees that nobody wants the result, and leaves out the work.

| Option | Does |
|---|---|
| `NAME` | measures only those with this in their name |
| `--time 500` | measures each one for so many milliseconds |
| `--save FILE` | writes the times to a file |
| `--against FILE` | compares with times that were written |
| `--keep FILE` | compares with that file if it is there, then writes the times into it |
| `--json` | an object a line, with picoseconds, and `before` and `real` when there is an earlier time |

`time` is the median of many samples. `spread` is how far a sample is from it, by the median too, so a few slow ones say nothing. A change counts when it is more than three times the spread and more than 1%. Both runs need the same machine with nothing else to do: a busy one makes everything slower, and nothing in the numbers tells that apart.

`bench.measure(&sys, &case, nanoseconds)` gives the `bench.Sample` of one, with `time` and `spread` in picoseconds.

## Example

```
use std.bench
use std.time

main := (sys: System) {
    one := bench.Case("add", () { bench.keep(sys.cores() + 1) })
    got := bench.measure(&sys, &one, 5 * time.millisecond)
    sys.stdout.print("{got.time > 0} {got.spread >= 0}")
    sys.stdout.print("{bench.run(&sys, &[]) > 0}")
}
```
```output
True True
error: nothing to measure
True
```
