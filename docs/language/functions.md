# Functions

A function is a value: parameters, what it gives, and a block.

```
add := (a: int, b: int) -> int { a + b }
greet := (sys: System, name: str) { sys.stdout.print("hello {name}") }
```

Without `->`, it gives `()`. Its type is written `(int, int) -> int`. Functions can call themselves and each other.

## Calls
`add(1, 2)` or `add(a = 1, b = 2)`. Named values come after unnamed ones. Names work where the function itself is known; a function that was passed along has only its type, `(int, int) -> int`, and that has no names. No two functions share a name.

A parameter can have a **default**, which is taken when a call leaves it out:

```
page := (title: str, width: int = 80, mark: str = "-") -> str { "{title} {width} {mark}" }
wide := () -> str { page("snacc", width = 120) }
```

The default is worked out anew for each call that needs it, as if it were a function of its file. So it does not know the other parameters. A function written in a block has none, since it is a value like any other. A parameter of type `&T` can have `&[]` or another value made there: the call makes it and lends it.

## Where the types are known
A function that goes where a function of a known type is wanted can leave out its types: those of its parameters, and what it gives.

```
use std.lists
above := (xs: &List(int), limit: int) -> List(int) { xs.filter((x) { x > limit }) }
total := (xs: &List(int)) -> int { xs.fold(0, (sum, x) { sum + x }) }
```

`filter` wants a `(&int) -> bool` here, so that is what this one is. Some can be written and others left out. A function with a name says all of them, since its first line is what others read. Arguments are read from left to right, so a function that takes another one and a value that says its type has the function last.

A variant or a record with fields can stand where a function is wanted: `names.map(Some)`.

## The dot
`x.name` looks in one order: a module's definition, then a field of the value, then a method of its type. A method is called on `x`: `c.twice()`. References are followed on the way.

The dot borrows `x` as the function asks: `&self` reads it, `&mut self` changes it. **A method that changes what stands left of the dot ends in `!`**, since the dot hides the `&mut`. Everywhere else the `&mut` is written, and so no other name has a `!`. The arguments are worked out before `x` is borrowed, so `xs.push!(xs.len())` is fine.

## Written out or called
A call of a short function is written out in its caller, and `inline` in [`package.Build`](../tools/packages.md) says for the whole program what is short. For one function, `@Inline` decides:

```
@Inline(Always)
mixed := (a: u32, b: u32) -> u32 { (a *% 31) +% b }

@Inline(Never)
failed := (code: int) -> str { "failed with {code}" }
```

- `@Inline(Always)` writes the function out at each call, however long it is. One that would stand inside itself is refused.
- `@Inline(Never)` leaves each call a call, so the function keeps a name of its own in a profile.
- `snacc debug why FILE` says for each call what became of it.

`@PerLevel` compiles a function for each level of the CPU: [lanes](lanes.md#for-each-level).

## Surrounding names
A name in a block can be the same as one outside of all functions, and hides it there. So a new definition never breaks a block that is there already. Two names of one function cannot be the same.

A function written in a block can read the names around it. It holds references to them, so it follows the rules for [references](references.md). To change something, it needs a `&mut` parameter.

```
above := (xs: &List(int), limit: int) -> int { count_if(xs, (x) { x > limit }) }

count_if := (xs: &List(int), keep: (int) -> bool) -> int {
    mut n := 0
    for x in xs { if keep(x) { n += 1 } }
    n
}
```

## The outside world
A program starts at `main` and is handed everything it may touch. A function can print or read a file only if it was given the means, so its first line tells what it can do.

```
main := (sys: System) -> int {
    sys.stdout.print("hello")
    0
}
```

`main` gives the exit code, nothing, or a `Result`: see [errors](errors.md#main).
