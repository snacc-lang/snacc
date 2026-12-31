# Compile time

Values of a file, and values behind an `@`, are evaluated while compiling. The code is ordinary, and the program contains only the result.

```
squares := (n: int) -> List(int) {
    mut out: List(int) = []
    for i in 0..n { out.push!(i * i) }
    out
}
table := squares(256)
```

`@` stands like `&` and `-`: it takes everything up to the next operator, so `@squares(4)[1]` is one number, and `@(a + b)` needs the parentheses.

A value of a file is always evaluated while compiling, so it has no `@` and costs nothing at run time. Inside a function an `@` does the same for one value.

## Deciding what is written
An `@` in front of the whole condition of an `if` or of an arm decides it while compiling, and only what holds is written into the program:

```
printed(T) := (value: &T) -> str {
    if @(T.variants.len() == 0) { return T.name }
    "{value}"
}
```

Everything is still checked. What is left out is not worked out though, so `@panic("...")` in a place that is written refuses the program, and in one that is not does nothing.

## What it can see
Everything that a file defines, and the type parameters around it. A name of the function around it is refused, since it is only known when the program runs.

Nothing outside can be reached: there is no `System` while compiling. Building a program can therefore do nothing to the machine it is built on. That holds for a package with `raw` too: an address that is no place of the program and a call of the system are refused with `compile.value.failed`.

## What can stay
Numbers, `str`, functions, lists, tuples, records and variants, however deep. A map too: it is a record of lists. These cannot:

| Value | Why |
|---|---|
| an `any` | it holds what is only there while compiling |
| a reference | what it points at is gone |
| an `Rc` | it counts its owners, and nothing in the program itself changes |
| a type with `drop!` | there is one of each, and it would go before the program runs |

They can all be used on the way there.

A program and its constants together have room for 252 MB. More is refused with `compile.value.kept`.

## When it fails
A panic while compiling refuses the program, and says which calls led there. So a check that costs nothing at run time is a function that panics.

Something that never ends is refused too, and so is what needs 256 MB of memory or 64 MB of calls. A panic keeps its own code. The first two limits are [settings](../tools/packages.md#settings).

A value that takes long is worked out by the machine code of its functions, in a process that Linux lets do nothing but compute. It needs no more memory than the compiler allows, or gives no answer, and one that can come to a `raw` of the program is never worked out that way. The answer is the same either way.

Only what the program needs is worked out: an unused value of a file is left out.

## Both times agree
The compiler turns every function into one middle form. The machine code is made of that, and so is what runs here. There is no second meaning of `+` that could differ.

## The same each time
The same files built for the same target give the same bytes, on every machine, in every directory and on every day. Nothing about where or when it was built goes into a program.

A function that is given no clock, no random source and no files gives the same for the same values. Maps go through their keys in the order in which those came, `list` gives names in order, and floats have the same bits on every machine and behind an `@`. What differs from run to run comes from the [system](system.md), so it stands in a signature.
