# Unused things
What each of them finds stands in [checks](../../../../docs/tools/checks/all.md).

## `unused.allow`
```
use std.check
@check.Allow("plain.identity", "the table reads better")
f := (n: int) -> int { n + 1 }
main := () { _ = f(1) }
```

## `unused.fill`
```
f := (n: int) -> int {
    mut all: List(int) = []
    for i in 0..n { all.push(i) }
    n
}
```

## `unused.import`
```
use std.maps
main := () { }
```

## `unused.mutable`
```
main := (sys: System) {
    mut n := 4
    sys.stdout.print("{n}")
}
```

## `unused.name`
```
main := () { n := 4 }
```

## `unused.shadowed`
```
use std.lists
List(T) { pub reversed := (&self) -> List(T) { [] } }
main := () { _ = [1].reversed() }
```

## `unused.raw`
A line of `package.sn` says `raw = True` for a package in which no file names `raw` or uses `std.c`.

## `unused.write`
```
f := (n: int) -> int {
    mut m := n
    m = 2
    m = n * 2
    m
}
```
