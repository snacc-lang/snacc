# Type parameters

## `type.parameter.count`
The number of type parameters is wrong.

```
f := (all: List(int, int)) { _ = all }
```

## `type.parameter.unclear`
A type parameter cannot be worked out.

```
f(n: int) := () -> int { n }
main := () { _ = f() }
```

## `type.parameter.wanted`
An argument says one number for a type parameter, and the wanted result another. What the function
works out depends on which of them it is, so write it: `int(a)` for the argument, or `int(..)` around
the call.

```
add(T: Integer) := (a: T, b: T) -> T { a +% b }
f := (a: u8) -> int { add(a, a) }
```

## `type.parameter.constant`
A value parameter gets something that only code gives. Types are checked before any code runs, so a number, a constant and `+ - * / %` of them can stand there, and no call.

```
Mod(p: int) := (n: int)
k := "five".len()
main := () { m: Mod(k) = Mod(1), _ = m }
```

## `type.parameter.value`
A type stands for a value parameter, or a value for a type.

```
Mod(p: int) := (n: int)
main := () { m: Mod(int) = Mod(1), _ = m }
```

## `type.parameter.range`
A value parameter gets a number that may not fit, or a sum gives one that its type does not have.

```
Mod(p: u8) := (n: int)
main := () { m: Mod(256) = Mod(1), _ = m }
```

## `type.parameter.place`
Type parameters are given to a function and not to its type.

```
Box(T) := (items: List(T)) {
    new := () -> Box(T) { Box(items = []) }
}
main := () { e := Box(int).new(), _ = e.items.len() }
```

## `type.test.parameter`
A test asks for the type of something that is no type parameter.

```
main := () { x := True is str, _ = x }
```

## `type.test.blank`
`_` stands for a type outside of a test.

```
f := (x: List(_)) -> int { x.len() }
main := () { _ = f([1]) }
```

## `type.assert.unique`
A test asks for a type that has `drop`, or that leads to one: through a field, a `&`, a function or an `any`.

```
use std.fs
f(T) := (_: &T) -> int { T is List(fs.Dir) => 1, 2 }
main := () { _ = f(&1) }
```

## `type.scope.leaves`
A type that only an arm or a round knows is needed outside of it.

```
f(T) := (x: T) {
    mut last := []
    if T is List(I) { for one in x { last.push(one) } }
}
main := () { f([1]) }
```

## `type.reflection.field`
`.@` gets something that is no field of this type.

```
f(T) := (value: &T, n: int) { for v in @T.variants { for f in @v.fields { _ = &n.@f, _ = value } } }
main := () { f(&(1, 2), 1) }
```

## `type.reflection.variants`
The type has no variants.

```
f := () -> int { x := 3, bits.tag(&x) }
```

## `type.instance.depth`
A function or type uses itself with ever larger types, or a value needs functions that call 1024 deep.

```
Nest(T) := End | More(Nest(List(T)))
```

## `type.stack.size`
The values of a function take more than 64 MB of the stack.
