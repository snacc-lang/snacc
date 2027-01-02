# How types are written

## `grammar.type.missing`
A type is missing.

```
Size := -1
```

## `grammar.type.empty`
A type has neither fields nor variants.

```
Point := ()
```

## `grammar.type.brackets`
Brackets stand around one type without a name. That is neither a record nor a plain second name.

```
Metres := (f64)
```

## `grammar.type.function`
The type of a function is written in another way.

```
f := (go: int -> int) -> int { go(1) }
```

## `grammar.type.return`
The type of a function does not say what it returns.

```
Shape := interface { grow: (&self, int) }
```

## `grammar.type.never`
`Never` stands somewhere else than behind `->`.

```
Door := (never: Never)
```

## `grammar.variant.missing`
A variant is missing behind a `|`.

```
Color := Red | 3
```

## `grammar.interface.missing`
An interface is missing behind the `:` of a type parameter.

```
f(T: Ord +) := (from: T) { _ = from }
```

## `grammar.interface.member`
An interface asks for something that is no function.

```
Shape := interface { sides: int }
```

## `grammar.method.type`
Methods stand behind something that is no type of its own.

```
Count := int { half := (&self) -> int { self / 2 } }
```

## `grammar.method.interface`
Methods are added to an interface.

```
Shape := interface { area: (&self) -> int }
Shape { twice := (&self) -> int { self.area() * 2 } }
```

## `grammar.method.function`
A block of methods has something else in it.

```
Point := (x: int) { zero := 0 }
```

## `grammar.default.place`
A default stands where nobody could leave the value out.

```
main := () { f := (x: int = 3) -> int { x }, _ = f(1) }
```

## `grammar.default.order`
A parameter without a default follows one that has one.

```
Pair(A = int, B) := (a: A, b: B)
```

## `grammar.default.inferred`
A parameter whose type is worked out has a default.

```
f(T = int) := (a: T) -> T { a }
```

## `grammar.parameter.name`
A parameter has no name.

```
f: (int) -> int
```

## `grammar.parameter.type`
A parameter has no type.

```
twice := (x) -> int { x * 2 }
```

## `grammar.parameter.case`
A type parameter is not capitalized, or a value parameter has no type.

```
f(n) := (x: int) { }
main := () { }
```

## `grammar.parameter.value`
A value parameter has a type that cannot be known while compiling.

```
f(name: str) := (n: int) { _ = n }
```

## `grammar.pattern.invalid`
This cannot be a pattern. A call is none, and neither is a list: bind it, and test its length with `and`.

```
f := () -> int { g(1) := 2, 1 }
```

## `grammar.pattern.type`
A pattern has a type in it.

```
main := () { (a, b): (int, int) = (1, 2), _ = a + b }
```

## `grammar.pattern.place`
A `|` stands outside of patterns and types.

```
f := (n: int) { n | 1 => return }
```
