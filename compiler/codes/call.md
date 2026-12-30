# Calls and fields

## `field.name.unknown`
The value has no such field or method.

```
main := () { _ = [1, 2].length() }
```

## `field.function.unknown`
The type has no such function.

```
f := () -> int { int.lowest() }
```

## `field.method.uncalled`
A method is named and not called.

```
f := (all: &mut List(int)) { add := all.push! }
```

## `field.method.place`
A method is called on its type, or a function of a type on a value.

```
Hash := interface { block: () -> int }
f := (h: &Hash) -> int { h.block() }
```

## `call.value.function`
This is not a function.

```
f := (n: int) -> int { n(1) }
```

## `call.type.fields`
A type is used as if it had other fields, or none.

```
f := () -> Option(int) { None(1) }
```

## `call.argument.count`
Too many or too few values are given.

```
add := (a: int, b: int) -> int { a + b }
main := () { _ = add(1, 2, 3) }
```

## `call.argument.missing`
A value is missing.

```
add := (a: int, b: int) -> int { a + b }
main := () { _ = add(1) }
```

## `call.argument.unknown`
No parameter has this name.

```
area := (width: int, height: int) -> int { width * height }
main := () { _ = area(width = 1, heigth = 2) }
```

## `call.argument.order`
A value without a name follows one with a name.

```
area := (width: int, height: int) -> int { width * height }
main := () { _ = area(width = 1, 2) }
```

## `call.argument.twice`
A value is given twice.

```
area := (width: int, height: int) -> int { width * height }
main := () { _ = area(width = 1, width = 2) }
```

## `try.value.type`
`?` does not fit the value or the function.

```
f := (yes: bool) -> bool { yes? }
```

## `equal.function.shape`
`==` or `hash` stands alone or away from its type, or is no function that `==` or `hash.of` can call.

```
Low := (n: int) {
    hash := (&self) -> int { self.n }
}
```
