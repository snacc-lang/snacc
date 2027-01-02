# Interfaces

An interface names what a type can do, so that one function can work with many types. You use it as a bound, `T: Area`, or as a value, `any Area`.

```
Area := interface { area: (&self) -> int }

Square := (side: int) { area := (&self) -> int { self.side * self.side } }
Disc := (radius: int) { area := (&self) -> int { 3 * self.radius * self.radius } }

// One type at a time, decided when compiling.
larger(T: Area) := (a: T, b: T) -> T { a.area() > b.area() => a, b }

// Different types together, decided when running.
total := (shapes: &List(any Area)) -> int {
    mut sum := 0
    for s in shapes { sum = sum + s.area() }
    sum
}
```

## Which types fit
A type fits when it has the functions of the interface. You don't have to declare it. When you do, with `is` behind the type, a mistake is refused right there and not where somebody uses it:

```
Area := interface { area: (&self) -> int }
Square := (side: int) is Area + Shown {
    area := (&self) -> int { self.side * self.side }
    str := (&self) -> str { "{self.side} by {self.side}" }
}

Circle := (radius: int) { area := (&self) -> int { 3 * self.radius * self.radius } }
Circle is Area
```

The second form is for a type that exists already, also one of another file. A claim changes nothing else.

Functions that a file [adds to a type](types.md#adding-functions-to-an-existing-type) count too, where that file is used. An interface can be defined in another file, like any type: `T: shapes.Area`. There is no inheritance. To reuse a type, hold one as a field.

## What the language calls
Some functions of a type are called by the language itself. Each stands in an interface of [core](../library/core.md):

| Interface | Function | Called by |
|---|---|---|
| `Shown` | `str` | `"{value}"`, also for a value inside of another one |
| `Keyed(K)` | `==`, `hash` | `==`, and a map or a set that looks for a key |
| `Ord` | `<` | `<`, `>`, `<=`, `>=`, sorting |
| `Next(T)` | `next` | `for`, once a round |
| `Dropped` | `drop` | the end of a value |

`str`, `==`, `hash`, `<` and `drop` must look as they do there, even without a claim. Every value has a `str`, so a type that claims `Shown` must have one of its own, and one that claims `Dropped` a `drop`.

## `any`
`any Area` holds a value of any type that fits. A value becomes one wherever an `any` is expected.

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

**An `any` is never copied, unless its interface asks for `copy: (&self) -> Self`.** So it can hold a value that has a [`drop`](types.md#owning-something), such as an open file, and a `&` to one can be lent of what holds references. Where several have to own it, put it in an `Rc`. An `any` that can be copied takes neither of the two.

## As the type of a parameter
An interface as the type of a parameter is a type parameter without a name. Any type that fits can be passed, and the function can use only what the interface has.

```parts
sum := (one: &Area, other: &Area) -> int { one.area() + other.area() }
```

## `Self` and functions without `self`
Inside an interface, `Self` is the type that fits.

A function without `self` is called on the type and not on a value. So a function can make a `T`, or ask something about it before there is one:

```
Hash := interface { new: () -> Self, push: (&mut self, u8) -> (), done: (&self) -> int, block: () -> int }

Mac(H: Hash) := (inner: H) {
    new := (key: str) -> Mac(H) {
        mut inner := H.new()
        for b in key.bytes() { inner.push(b) }
        Mac(inner)
    }
    room := () -> int { @(H.block() * 2) }
}
```

An interface with `Self` or with a function without `self` can only be a bound, since behind `any` the type isn't known.

## Bounds
Without a bound you can move, keep, copy and point at a `T`, and nothing more: `twice(T) := (x: &T) -> (T, T) { (x.copy(), x.copy()) }`. A bound says what else it can do. `+` joins several:

```
Sized := interface { size: (&self) -> int }
largest(T: Ord + Sized) := (a: T, b: T) -> int { a < b => b.size(), a.size() }
```

Two interfaces of one bound can name the same function. That is one function, since a type has each name once. If no function could be both, the bound is refused.

### Numbers
| Bound | Types | What `T` can do |
|---|---|---|
| `Integer` | the integers | the operators of integers, with literals up to 127 |
| `Float` | `f32`, `f64` | the operators and literals of floats |
| `Number` | both | what both have: `+ - * /`, comparing and literals |

```
total(T: Integer) := (all: &List(T)) -> T {
    mut out: T = 0
    for one in all { out = out + one }
    out
}
```

### Numbers and your own types
A type of yours is never a `Number`, because `Number` promises literals. To write one function for numbers and your types, ask for the [functions of the operators](machine.md#operators-are-functions), which every number has:

```
Add := interface { +: (self, Self) -> Self }
Vector := (x: int, y: int) { + := (self, other: Vector) -> Vector { Vector(self.x + other.x, self.y + other.y) } }
total(T: Add) := (first: T, rest: List(T)) -> T {
    mut out := first
    for one in rest { out += one.copy() }
    out
}
sums := (total(1, [2, 3]), total(0.5, [1.0]), total(Vector(1, 2), [Vector(3, 4)]))
```

## Interfaces with type parameters
An interface can have type parameters, and a bound fills them in: `Source(int)` gives numbers. A bound can also use the type parameters before it, and then each call works them out:

```
Source(T) := interface { next: (&mut self) -> Option(T) }

collect(T, I: Source(T)) := (from: I) -> List(T) {
    mut rest := from
    mut out: List(T) = []
    for x in &mut rest { out.push(x) }
    out
}
```

A type parameter of a type or an interface can have a [default](generics.md#defaults) too.
