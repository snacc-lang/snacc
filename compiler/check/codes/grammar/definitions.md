# How definitions are written

## `grammar.definition.missing`
A file has something that defines nothing.

```
1 + 2
```

## `grammar.definition.sign`
A definition has another sign than `:=`.

```
limit = 10
```

## `grammar.definition.mutable`
A value of a file is `mut`.

```
mut count := 0
```

## `grammar.definition.parameters`
A value has type parameters.

```
a(T) := 1
```

## `grammar.operator.derived`
An operator is defined that follows from another one.

```
Size := (n: int) { > := (&self, other: &Size) -> bool { self.n > other.n } }
```

## `grammar.test.name`
A test has no name, or one with a value in it.

```
test { 1 + 1 == 2 }
```

## `grammar.function.place`
A function with type parameters stands inside of another one. There it is one value, and not one for each type: define it beside the function that uses it.

```
f := () -> int { one(T) := (x: T) -> T { x }, one(1) }
```

## `grammar.test.place`
A test stands inside of something.

```
f := () { test "a" { True } }
```

## `grammar.use.module`
`use` names no module.

```
use std.()
```

## `grammar.use.name`
One name is given to several modules.

## `grammar.use.path`
`use` of a file has no path.

```
f := () -> str { use notes }
```

## `grammar.attribute.place`
An attribute stands where nothing can read it. One of your own goes on a type, a variant or a field.

```
@1 Shape := interface { @2 area: (&self) -> int }
```

## `grammar.visibility.place`
`pub` or `priv` stands where it says nothing.

```
pub use std.fs
```

## `grammar.visibility.module`
`pub()` names no module.

```
pub() f := () -> int { 1 }
```
