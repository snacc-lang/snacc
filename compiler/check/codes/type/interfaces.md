# Interfaces

## `type.interface.missing`
The type does not fit the interface.

```
Shape := interface { area: (&self) -> int }
f(T: Shape) := (s: &T) -> int { s.area() }
Point := (x: int)
main := () { _ = f(&Point(1)) }
```

## `type.interface.shape`
The language calls `str` and `<` of a type by itself, so each has one shape: `(&self) -> str` and `(&self, &Self) -> bool`.

```
Dot := (x: int) { str := (&self) -> int { self.x } }
```

## `type.interface.clash`
Two bounds give one name to different functions, so no type fits.

```
A := interface { size: (&self) -> int }
B := interface { size: (&self) -> str }
f(T: A + B) := (x: &T) {}
```

## `type.interface.expected`
A bound is no interface.

```
f(T: int) := (from: T) { _ = from }
```

## `type.interface.place`
An interface stands where a type is needed.

```
Failure := (why: Error)
```

## `type.any.interface`
`any` has no interface behind it.

```
f := (a: any int) { _ = a }
```

## `type.any.unsafe`
`any` is used with an interface that speaks of `Self` or has a function without `self`.

```
Same := interface { same: (&self, &Self) -> bool }
f := (a: any Same) { _ = a }
main := () { f(1) }
```

## `type.interface.keeps`
A function that changes a value could keep what it is given, and who calls it through the
interface does not know the type behind it.

```
Takes := interface { take!: (&mut self, View(str)) -> () }
Bag := (parts: List(View(str)))
Bag { take! := (&mut self, one: View(str)) { self.parts.push!(one) } }
feed(T: Takes) := (to: &mut T) {}
main := () { mut bag := Bag([]), feed(&mut bag) }
```
