# Functions

A function takes parameters, returns a value and has a block. It is a value too, so you can pass it around like any other.

```
add := (a: int, b: int) -> int { a + b }
greet := (sys: System, name: str) { sys.stdout.print("hello {name}") }
```

Without `->`, a function returns `()`. Its type is written `(int, int) -> int`. Functions can call themselves and each other.

## Calls
Arguments can be named: `add(1, 2)` or `add(a = 1, b = 2)`. Named ones come after unnamed ones. Names work where the function itself is known. A function that was passed along has only its type, `(int, int) -> int`, which has no names. There is no overloading: no two functions share a name.

### Default values
A parameter can have a default, which is used when a call leaves it out:

```
page := (title: str, width: int = 80, mark: str = "-") -> str { "{title} {width} {mark}" }
wide := () -> str { page("snacc", width = 120) }
```

- The default is evaluated anew for each call that needs it, as if it were a function of its file. So it can't use the other parameters.
- A function written inside a block has no defaults.
- A parameter of type `&T` can default to `&[]` or another new value: the call makes it and lends it.

## Leaving out types
Where a function of a known type is expected, you can leave out the types of the parameters and of the result:

```
use std.lists
above := (xs: &List(int), limit: int) -> List(int) { xs.filter((x) { x > limit }) }
total := (xs: &List(int)) -> int { xs.fold(0, (sum, x) { sum + x }) }
```

`filter` expects a `(&int) -> bool` here, so that is the type of the function passed to it. You can write some of the types and leave out others. A named function writes all of them.

A parameter without a type can be a pattern that always fits, so a pair is taken apart where it is named: `counts.pairs().list().sorted_on(((word, n)) { (-n, word) })`.

Arguments are read from left to right. So a function that takes another function, and a value that tells its type, takes the function last.

A variant or a record with fields can stand where a function that takes its fields is expected: `dir.read(path).map_err(Unread)`.

## The dot
`x.name` is looked up in this order: a definition of a module (unless `x` is a local name), then a field of the value, then a method of its type. References are followed on the way.

A method is called on `x`, as in `c.twice()`, and borrows it as it asks: `&self` reads `x`, `&mut self` changes it. **The name of a method that changes is like any other.** What it is called on has to be a `mut` name, or be reached through a `&mut`, and a call on anything else is refused with the name of the method. Everywhere else you write `&mut` in the call.

The arguments are evaluated before `x` is borrowed, so `xs.push(xs.len())` is fine.

## Written out or called
A call of a short function is inlined into its caller. The setting `inline` in [`package.Build`](../tools/packages.md#settings) says what counts as short for the whole program. For one function, `@Inline` decides:

```
@Inline(Always)
mixed := (a: u32, b: u32) -> u32 { (a *% 31) +% b }

@Inline(Never)
failed := (code: int) -> str { "failed with {code}" }
```

- `@Inline(Always)` inlines the function at each call, however long it is. A function that would have to be inlined into itself is refused.
- `@Inline(Never)` keeps every call a call, so the function shows under its own name in a profile.
- `@Inline(Cold)` does the same for what rarely runs, such as making room in a list that is full. The function saves every register that it uses, so a loop with such a call keeps its values in registers. The branch that leads to such a call, or to a panic, is written behind the rest of the function.
- `snacc debug why FILE` says for each call what happened to it.

`@PerLevel` compiles a function for [each level of the CPU](lanes.md#for-each-level).

## Surrounding names
A name in a block can be the same as one outside all functions, and hides it there. So adding a definition to a file never breaks an existing block. Inside one function a name can't hide another, though two blocks beside each other can both use it.

A function written inside a block can read the names around it. It holds [references](references.md) to them and follows their rules. Of a record it borrows only the fields that it names, so in `self.items.retain((x) { x < self.limit })` the function leaves `items` free. To change something, it needs a `&mut` parameter.

**So it can't outlive the names it reads**, and `adder := (by: int) -> (int) -> int { (n) { n + by } }` is refused. Write such a function where `by` lives on, or give it `by` at each call. A function that makes one and needs what it does takes the rest as a parameter: `adding(R) := (by: int, rest: ((int) -> int) -> R) -> R { rest((n) { n + by }) }`.

```
above := (xs: &List(int), limit: int) -> int { count_if(xs, (x) { x > limit }) }

count_if := (xs: &List(int), keep: (int) -> bool) -> int {
    mut n := 0
    for x in xs { if keep(x) { n += 1 } }
    n
}
```

## The outside world
A program starts at `main`, which is handed [everything the program may touch](system.md).

```
main := (sys: System) -> int {
    sys.stdout.print("hello")
    0
}
```

`main` returns the exit code, nothing, or a `Result`: see [errors](errors.md#main).
