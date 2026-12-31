# Interfaces

An interface names what a type can do. A type fits when it has those functions; nothing has to be declared. Functions that a file [adds](types.md) to a type count too, where that file is used. It is used in two ways: as a bound, `T: Area`, or as `any Area`. An interface can stand in another file, like every type: `T: shapes.Area`.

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

`any Area` holds a value of any fitting type. A value becomes one where an `any` is expected. Inside an interface, `Self` is the fitting type. An interface that speaks of `Self` can only be a bound: behind `any` nobody knows which type stands there.

A function without `self` is asked of the type, not of a value. So a function can make a `T`, or read what is known of it before there is one:

```
Hash := interface { new: () -> Self, push!: (&mut self, u8) -> (), done: (&self) -> int, block: () -> int }

Mac(H: Hash) := (inner: H) {
    new := (key: str) -> Mac(H) {
        mut inner := H.new()
        for b in key.bytes() { inner.push!(b) }
        Mac(inner)
    }
    room := () -> int { @(H.block() * 2) }
}
```

Such an interface can only be a bound too.

The items of a list can differ where an `any Part` is wanted, when a list of `any Part` is a `Part` itself:

```
Part := interface { put: (&self) -> str }
str { put := (&self) -> str { self.copy() } }
int { put := (&self) -> str { "{self}" } }
List(T: Part) { put := (&self) -> str { mut out := "", for one in self { out = "{out}{one.put()}" }, out } }

line := (what: any Part) -> str { what.put() }
said := (n: int) -> str { line(["found ", n, [" of ", "all"]]) }
```

An interface can also be the type of a parameter. That is a type parameter without a name: any type that fits can be given, and the function can use what the interface has and nothing else.

```parts
sum := (one: &Area, other: &Area) -> int { one.area() + other.area() }
```

Without a bound a function can move, keep, copy and point at a `T`, and nothing more: `twice(T) := (x: &T) -> (T, T) { (x.copy(), x.copy()) }`. A bound says what else it can do, and `+` joins several:

```
Sized := interface { size: (&self) -> int }
largest(T: Ord + Sized) := (a: T, b: T) -> int { a < b => b.size(), a.size() }
```

What is bound by `Integer` has the operators of integers too, with literals up to 127:

```
total(T: Integer) := (all: &List(T)) -> T {
    mut out: T = 0
    for one in all { out = out + one }
    out
}
```

`Float` does the same for `f32` and `f64`, so also with their operators and literals only, and `Number` takes both, with what both have: `+ - * /`, comparing and literals.

A type of yours is no `Number`, which promises literals. For work that numbers and your types share, ask for the [functions of the operators](machine.md#operators-are-functions). Every number has them:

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

An interface can have type parameters, and a bound fills them in: `Source(int)` gives numbers. A bound can also speak of the type parameters that stand before it. Then the call finds them out:

```
Source(T) := interface { next!: (&mut self) -> Option(T) }

collect(T, I: Source(T)) := (from: I) -> List(T) {
    mut rest := from
    mut out: List(T) = []
    for x in &mut rest { out.push!(x) }
    out
}
```

A type parameter of a type or an interface can have a default too: `Result(T = (), E = any Error)`. Those without one stand first. The type parameters of a function are inferred, so they have none.

Two interfaces of one bound can name the same function. That is one function, since a type has every name once. Where no function could be both, the bound is refused.

There is no inheritance. To reuse a type, hold one as a field.
