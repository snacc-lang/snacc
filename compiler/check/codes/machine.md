# C and the machine

## `raw.file.denied`
`raw` stands in a file that may not reach the machine.

```
f := (at: int) -> int { raw.word(at) }
```

## `foreign.function.library`
A function without a body does not say which library of C has it, or the name that it gives is empty
or has a zero byte, where the system would stop reading.

## `foreign.target.missing`
The program is built for a target that cannot load libraries of C, and calls a function of one. A
WebAssembly module (`--target wasm32-wasi`) has only what whoever runs it gives, which `std` uses.
It also calls nothing by an address, so `@c.Address`, `@c.Indirect`, a function given to C and
`raw.entered` are refused the same way.

## `foreign.function.type`
A function of C takes or gives something that C has not.

## `foreign.attribute.value`
An attribute of `std.c` that says how a record is laid out is not written out. The layout is needed
before any code runs.

## `foreign.variadic.type`
C has no type for a value that stands for `...`, so it passes an `f32` as an `f64`, and a `bool` or
a number of 1 or 2 bytes as an `i32`. The declaration says the type that goes there.

## `foreign.variadic.value`
`@c.Variadic` is read while a function is checked, so it stands there itself and not a second name
of it.

## `foreign.callback.type`
C cannot call a function of this type, or the function of C that takes one is a method. What C
gives to a callback and gets back is a number, a `bool`, a `c.Pointer` or a record of them that is
aligned to at most 16 bytes.

## `foreign.callback.name`
C is given the function that is written at the call, by its name, and it stands outside of all
functions. C holds an address and nothing else, so what a closure captures would not be there.

## `foreign.callback.generic`
A function with type parameters is one function for each type, and C calls one.

## `foreign.callback.value`
A function of C that takes a function is only called by its name. As a value it could be given any
function, and C can only be given one that is known while compiling.

## `raw.address.lost`
`raw.address` was given a `&` to an `any` that somebody else made. Such a `&` is a copy of the two
words of the `any`, so it does not say where that stands. `raw.address(&x)` of a name `x` that holds
the `any` itself does, also for an item or a field.

## `raw.instruction.missing`
`raw.emit` was given an empty list for the processor that the program is made for, which says that
it has no such instruction.

## `raw.instruction.long`
One `raw.emit` takes at most 16 bytes of x86-64 and 4 instructions of AArch64.

## `raw.instruction.unwritten`
The instructions of `raw.emit` are written out as numbers where it stands, as `[0x90]`.

## `raw.system.missing`
A program without an operating system has none to call.

## `c.system.missing`
A program without an operating system has no C libraries, since nothing is there to load them.
