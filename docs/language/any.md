# Values of any type

`any Area` holds a value of any type that fits the [interface](interfaces.md) `Area`. A value becomes one wherever an `any` is expected.

The items of a list can be of different types where an `any Part` is expected, if a list of `any Part` is a `Part` itself:

```
Part := interface { put: (&self) -> str }
str { put := (&self) -> str { self.copy() } }
int { put := (&self) -> str { "{self}" } }
List(T: Part) { put := (&self) -> str { mut out := "", for one in self { out = "{out}{one.put()}" }, out } }

line := (what: any Part) -> str { what.put() }
said := (n: int) -> str { line(["found ", n, [" of ", "all"]]) }
```

Where a `&any Area` is wanted, a `&x` can be given if `x` fits, and in generic code a `&C` with `C: Area`. Nothing is copied, and `x` stays borrowed. A `&any` itself is lent only as the one that it is, and a `&mut x` is never a `&mut any Area`, since `=` through it could put a value of another type there. So a type that keeps a clock needs no type parameter for it:

```
use std.time

Timer := (clock: &any time.Clock, from: int) { elapsed := (&self) -> int { self.clock.steady() - self.from } }
start(C: time.Clock) := (clock: &C) -> Timer { Timer(clock, clock.steady()) }
```

## Copying
**An `any` is never copied, unless its interface asks for `copy: (&self) -> Self`.** So it can hold a value that has a [`drop`](types.md#owning-something), such as an open file, and a `&` to one can be lent of what holds references.

```wrong
Area := interface { area: (&self) -> int }
pair := (shape: any Area) -> (any Area, any Area) { (shape.copy(), shape) }
```

Often a `&any Area` is enough. Where several have to own it, put it in an [`Rc`](references.md#several-owners-with-rc):

```
Area := interface { area: (&self) -> int }
pair := (shape: any Area) -> (Rc(any Area), Rc(any Area)) {
    shared := Rc(shape)
    (shared.copy(), shared)
}
```

Or the interface asks for `copy`, and then each copy is a value of its own:

```
Area := interface { area: (&self) -> int, copy: (&self) -> Self }
pair := (shape: any Area) -> (any Area, any Area) { (shape.copy(), shape) }
```

What holds an `any` that is not copied has no `copy` either, such as an `http.Response`.

### Only what can be copied
An `any` that can be copied takes no value with a `drop`, and a `&` to one is not lent of what holds references:

```wrong
Area := interface { area: (&self) -> int, copy: (&self) -> Self }
Door := (width: int) {
    area := (&self) -> int { self.width * 2 }
    drop := (&mut self) { self.width = 0 }
}
front := () -> any Area { Door(3) }
```

Leave `copy` out of the interface if nobody needs it. Otherwise give a type that shares the value:

```
Area := interface { area: (&self) -> int, copy: (&self) -> Self }
Door := (width: int) { drop := (&mut self) { self.width = 0 } }
Shared := (door: Rc(Door)) { area := (&self) -> int { self.door.value().width * 2 } }
front := () -> any Area { Shared(Rc(Door(3))) }
```

### A `copy` of an interface
In every interface, a `copy` that takes nothing is `(&self) -> Self`. Another function needs another name, and one that takes something is a function like any other:

```wrong
Sheet := interface { copy: (&self) -> int }
```

```
Sheet := interface { print: (&self) -> int }
Store := interface { copy: (&self, from: str, to: str) -> int }
```

## Asking what is in it
`T is Area` does not hold for an `any Area` that is not copied, since something with a `drop` [may be behind it](reflection.md). This prints `9 0`:

```
Area := interface { area: (&self) -> int }
Square := (side: int) { area := (&self) -> int { self.side * self.side } }

size(T) := (x: &T) -> int {
    T is Area => x.area()
    0
}
main := (sys: System) {
    shape: any Area = Square(3)
    sys.stdout.print("{size(&Square(3))} {size(&shape)}")
}
```

```output
9 0
```

A bound takes both, and the same `main` prints `9 9`:

```
Area := interface { area: (&self) -> int }
size(T: Area) := (x: &T) -> int { x.area() }
```

## Types that claim `Dropped`
A type that claims `Dropped`, or is given for a `T: Dropped`, has a `drop` of its own. An `any` that is not copied passes too, since what it holds may have one.

```wrong
Plank := (length: int) is Dropped
```

Leave the claim out. Every value can be dropped, so a function that only ends one needs no bound:

```
Plank := (length: int)
ended(T) := (x: T) { _ = x }
done := () { ended(3), ended(Plank(3)) }
```

## Its address
A `&` to an `any` is a copy of its two words, and has no address that [`raw`](raw.md) could give. What holds the `any` has one:

```wrong
pub(package)

Area := interface { area: (&self) -> int }
place := (shape: &any Area) -> int { raw.address(shape) }
```

```parts
pub(package)

Area := interface { area: (&self) -> int }
Room := (shape: any Area)
place := (room: &Room) -> int { raw.address(&room.shape) }
```
