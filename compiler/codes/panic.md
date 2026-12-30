# Panics

## `number.result.overflow`
A result does not fit.

```
f := (n: u8) -> u8 { n + 1 }
main := () { _ = f(255) }
```

## `number.convert.range`
A number does not fit the type it is made into.

```
f := (n: int) -> u8 { u8(n) }
main := () { _ = f(300) }
```

## `number.convert.whole`
A float that is made into an integer is not a whole number that fits.

```
f := (x: f64) -> int { int(x) }
main := () { _ = f(1.5) }
```

## `number.divide.zero`
Something was divided by zero.

```
f := (n: int) -> int { 10 / n }
main := () { _ = f(0) }
```

## `number.shift.range`
A shift is below 0, or as wide as the integer or wider.

```
f := (n: int) -> int { bits.shl(1, n) }
main := () { _ = f(64) }
```

## `index.item.bounds`
An item or part is outside the list or string.

```
f := (i: int) -> int { [1, 2, 3][i] }
main := () { _ = f(3) }
```

## `variant.field.other`
`value.@f` is a field of another variant than the value is.

## `panic`
The program called `panic`. What it says then has no code, only the cases of the suite write this one.

```
main := () { panic("nothing to do") }
```

## `memory`
There is no memory left.

```
main := () { _ = List.repeat(0, 1_000_000_000_000_000).len() }
```

## `memory.place.invalid`
A place was used where there is no memory, which only a mistake in the compiler or in `core` can do.

## `machine.level.missing`
The CPU lacks something of the `--level` that the program was built for.

## `foreign.callback.thread`
C called a function back on a thread that it made itself. Such a thread has no memory of this
program. Only a thread that runs the program can be given a callback, as `qsort` does.

## `stack`
There are too many calls inside each other: together they took more than the setting `stack`.

```
down := (n: int) -> int { down(n + 1) + 1 }
main := () { _ = down(0) }
```
