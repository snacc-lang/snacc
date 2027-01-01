# Compile time

The compiler can run your code while it compiles, and the program then contains only the result. This happens for the values of a file and for everything behind an `@`.

```
squares := (n: int) -> List(int) {
    mut out: List(int) = []
    for i in 0..n { out.push(i * i) }
    out
}
table := squares(256)
```

## `@`
A value of a file is always evaluated while compiling, so it needs no `@` and costs nothing at run time. Inside a function, `@` does the same for one value.

`@` binds like `&` and `-`: it takes everything up to the next operator. So `@squares(4)[1]` is one number, and `@(a + b)` needs the parentheses.

## Choosing which code is compiled
An `@` in front of the whole condition of an `if` or of an arm decides it while compiling, and only the branch that holds goes into the program:

```
printed(T) := (value: &T) -> str {
    if @(T.variants.len() == 0) { return T.name }
    "{value}"
}
```

The code that is left out is still checked, but not evaluated. So `@panic("...")` refuses the program if it is in code that is compiled, and does nothing otherwise.

## What compile-time code can use
It sees everything that a file defines, and the type parameters around it. A name of the surrounding function is refused.

Nothing outside is reachable: there is no `System` while compiling. This holds for a package with `raw` too: an address that is no place of the program, or a call of the system, is refused with `compile.value.failed`.

## What can end up in the program
Numbers, `str`, functions, lists, tuples, records and variants, however deeply nested. Maps too, since a map is a record of lists. These can't, though you can use them on the way:

| Value | Why |
|---|---|
| an `any` | it holds what only exists while compiling |
| a reference | what it points at is gone |
| an `Rc` | it counts its owners, and nothing in the program itself changes |
| a type with `drop` | there is only one of each, and it would be dropped before the program runs |

A program and its constants together have room for 252 MB. More is refused with `compile.value.kept`. An unused value of a file isn't evaluated.

## When it fails
A panic while compiling refuses the program with the code of the panic, and shows the calls that led there. So a check that costs nothing at run time is just a function that panics.

Code that never ends is refused too, and so is code that needs more than 256 MB of memory, or more stack for its calls than the program has, which is 1 GB unless the build says otherwise. The step and memory limits are [settings](../tools/packages.md#settings).

## How slow values are evaluated
A value that takes long is computed by the machine code of its functions, in a process that the system allows to do nothing but compute. That works on Linux, macOS and Windows for every target, WebAssembly too, so what is accepted for one target is accepted for the others. It gets no more memory than the compiler allows, or gives no answer. A value that can reach a `raw` of the program is never computed this way. The answer is the same either way.

Where no such process is to be had, for a target without a system or when the compiler itself is a WebAssembly module, the value is computed step by step. Then it may take 70 times `eval.steps`, which is what a process does in its time, so that nothing is refused there for its time. Its calls count as memory there, so one that goes millions of calls deep can need a larger `eval.memory`. A value that never ends is refused after minutes there.

Compile-time and run-time code come from the same intermediate form, so `+` means the same in both.

## Reproducible builds
The same files built for the same target give the same bytes, on every machine, in every directory and on every day. Nothing about where or when a program was built goes into it, but for one thing: with `--debug`, the program holds the directory it was built in, for the debugger.

A function that gets no right returns the same for the same arguments, apart from [addresses and cores](../design/isolation.md#what-it-does-not-promise). Maps list their keys in the order they were added, `list` gives names in order, and floats have the same bits on every machine and behind an `@`. Whatever differs between runs comes from the [system](system.md), so it shows in a signature.
