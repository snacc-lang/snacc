# Names

## `name.scope.unknown`
Nothing here has this name.

```
main := () { count := 1, _ = coutn }
```

## `name.member.unknown`
A module or type has nothing of this name.

```
use std.strings
main := () { _ = strings.upper("a") }
```

## `name.variant.unknown`
A type has no variant of this name.

```
Color := Red | Green
main := () { _ = Color.Blue }
```

## `name.module.unknown`
This is not a module.

## `name.module.type`
This is a type, and a module is needed.

```
Shape := Dot | Line
f := (x: Shape.Dot) -> int { _ = x, 0 }
```

## `name.value.type`
This is a type, and a value is needed.

```
main := () { size := u8, _ = size }
```

## `name.definition.case`
A name has the wrong casing.

```
Limit := 3
```

## `name.definition.twice`
A file defines a name twice, or a function gives a name that it has already to something else. A local name cannot be shadowed, in a pattern neither.

```
limit := 1
limit := 2
```

## `name.definition.private`
The name is not `pub`, or only for other modules.

```
use std.os
```

## `name.definition.underscore`
A definition, a field, a variant or what an interface asks for starts with `_`, which is for local names that nothing reads.

```
Pair := (_left: int)
```

## `name.local.twice`
A local name is already there.

```
f := () -> int {
    mut x := 3
    x := 4
    x
}
```

## `name.parameter.twice`
A type or value parameter has a name that is already there.

```
f(n: int) := (n: int) -> int { n }
```

## `name.test.twice`
A file has two tests of one name.

```
test "adds" { 1 + 1 == 2 }
test "adds" { 1 + 2 == 3 }
```

## `name.attribute.twice`
Something has an attribute twice.

```
Point := (
    @1
    @2
    x: int
)
```

## `name.method.twice`
A type has a method twice. Every type of the library has `str`, which strings use: no program adds one.

```
Point := (x: int) {
    zero := () -> int { 0 }
    zero := () -> int { 1 }
}
```

## `name.method.mark`
A name ends in `!`, as the names of methods that change did before 0.1. `snacc check --fix` takes it out.

```
main := () { mut xs := [1], xs.push!(2) }
```

## `name.method.private`
A method is not `pub`, or only for other modules.

## `name.method.hidden`
`==`, `hash`, `<` and `str` are asked of every value, so they are seen wherever the type is.

## `name.field.private`
A field is private, so only its module can make or read it.

```
f := () { make := System, _ = make }
```

## `name.import.private`
A module does not pass on what it uses.

## `name.self.place`
Something else than the first parameter of a method is called `self`.

```
f := (n: int, self: int) -> int { n + self }
```

## `name.variant.shared`
Several types have a variant of this name, or a type is called so too: `Shape.Dot` says which.

```
Shape := Dot | Line
Mark := Dot | Cross
main := () { x := Dot, _ = x }
```

## `name.system.none`
The library asks an operating system, and the target has none: leave out what calls the module.
