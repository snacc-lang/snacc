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
A place was used where there is no memory, which only a mistake in `raw`, in C or in the compiler
can do. A program that is built with `--guard` finds most of them where they begin.

## `memory.place.outside`
Memory was used in front of a piece or behind its end. Only a program with `--guard` says this and
what follows.

## `memory.place.freed`
Memory was used that is freed.

## `memory.place.spoiled`
Something wrote behind the end of a piece, or into one that is freed, and no `raw` did: C, or a
borrow of `raw.point`. It is only seen when the piece is freed or used again, or at the end.

## `memory.piece.twice`
A piece was freed twice, so it had two owners.

## `memory.piece.size`
A piece was freed with another size than it was allocated with: something wrote over the list that
owns it.

## `memory.piece.unknown`
What was freed is no piece, or not the beginning of one.

## `memory.piece.held`
`main` or a test is done, and nobody freed this. Its owner was overwritten.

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

## `machine.exception.raised`
The processor of a machine without an operating system raised an exception, such as for an address
that nothing is at. The message has its number, the address that was used, and that of the
instruction. The trace has the calls that led there.

## `hardware.port.outside`
A port was used that the `Ports` value does not hold. `only` narrows what it holds.

## `hardware.memory.own`
`devices.at` was asked for memory of the program itself, which is no device.

## `hardware.memory.outside`
A `Region` was read or written behind its end.

## `hardware.memory.misaligned`
A `Region` was read or written at a place that is no multiple of the size, as 4 bytes at 2. Only some
processors can do that, so none does.

## `hardware.line.outside`
An interrupt controller was asked for a line that it does not have.

## `hardware.function.kept`
A function that the machine keeps, for its console or to turn off, captured something. It gets the
`Machine` handed to it, and may capture nothing.

## `hardware.timer.rate`
The timer of a board cannot interrupt so often in a second, or so rarely. The message has the limits.
