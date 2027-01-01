# Common mistakes

What the compiler refuses most often when you start, and the fix. Each message has a code, and `snacc explain CODE` shows more.

## Changing a name that isn't `mut`
```wrong
main := (sys: System) {
    count := 0
    for price in [3, 4, 5] { count += price }
    sys.stdout.print("{count}")
}
```
```refused
main.sn:3:30: cannot change immutable `count` [change.name.immutable]
```
Write `mut count := 0`.

## `:=` where `=` is meant
```wrong
main := (sys: System) {
    mut count := 0
    count := 1
    sys.stdout.print("{count}")
}
```
```refused
main.sn:3:5: `count` is already defined: assign with `=` [name.local.twice]
```
`:=` always brings a new name. `count = 1` changes the one that is there.

## The same name again
```wrong
length := (given: Option(int)) -> int {
    if given is Some(given) { return given }
    0
}
main := (sys: System) { sys.stdout.print("{length(Some(3))}") }
```
```refused
main.sn:2:22: `given` is defined twice [name.definition.twice]
```
A name inside a function means one thing, so a pattern, a loop or a function in a block can't bring it again. Take another one: `if given is Some(it) { return it }`.

## Joining strings with `+`
```wrong
main := (sys: System) {
    one := "snac"
    sys.stdout.print(one + "c")
}
```
```refused
main.sn:3:22: `str` has no operator `+`: strings are joined by `{ }` [type.operator.unknown]
```
Write `"{one}c"`.

## Using a list after it moved
```wrong
main := (sys: System) {
    xs := [1, 2]
    ys := xs
    sys.stdout.print("{xs} {ys}")
}
```
```refused
main.sn:4:24: use of moved value `xs` [move.value.used]
```
`ys := xs` hands the list over. Write `xs.copy()` for a second one, or `&xs` to lend it: [moving and copying](../language/references.md).

## Changing what is borrowed
```wrong
main := (sys: System) {
    mut xs := [1, 2, 3]
    first := &xs[0]
    xs.push!(4)
    sys.stdout.print("{first}")
}
```
```refused
main.sn:4:8: cannot borrow `xs` while it is borrowed [borrow.value.busy]
```
`first` points into the list, which may move when it grows. Copy the item with `first := xs[0]`, or push after the last use of `first`.

## An `if` as a value
```wrong
sign := (n: int) -> int {
    if n < 0 { -1 } else { 1 }
}
main := (sys: System) { sys.stdout.print("{sign(2)}") }
```
```refused
main.sn:2:16: unused value of type `int` [block.line.unused]
```
An `if` has no value. Write `{ n < 0 => -1, 1 }`.

## A result that nobody takes
```wrong
main := (sys: System) {
    xs := [1, 2, 3]
    xs.len()
    sys.stdout.print("done")
}
```
```refused
main.sn:3:5: unused value of type `int` [block.line.unused]
```
Use the value, or drop it on purpose with `_ = xs.len()`. A function without `->` returns nothing: a last line that should be its result needs `-> Type`.

## A case that is missing
```wrong
Color := Red | Green | Blue
name := (c: Color) -> str {
    c is {
        Red => "red"
        Green => "green"
    }
}
main := (sys: System) { sys.stdout.print(name(Red)) }
```
```refused
main.sn:3:5: not covered: Blue [match.arm.missing]
```
Add `Blue => "blue"`. A `_ => ..` arm takes the rest, but then a new variant goes unnoticed.

## Using an `Option` as the value
```wrong
half := (n: int) -> Option(int) { n % 2 == 0 => Some(n / 2), None }
main := (sys: System) {
    n := half(4) + 1
    sys.stdout.print("{n}")
}
```
```refused
main.sn:3:10: `Option(int)` has no operator `+` [type.operator.unknown]
```
Say what `None` means: `half(4).or(0) + 1`, or `half(4)? + 1` in a function that returns an `Option`: [errors](../language/errors.md).

## No `sys`
```wrong
greet := () { sys.stdout.print("hi") }
main := (sys: System) { greet() }
```
```refused
main.sn:1:15: no `sys`: pass it in, as `main := (sys: System)` does [name.scope.unknown]
```
Only `main` has `System`. Hand on what the function needs: `greet := (out: &io.Output)` with `use std.io`, then `greet(&sys.stdout)`: [the outside world](../language/system.md).
