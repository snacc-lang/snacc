# std.bench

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
