# Types

## Records and variants
```
Point := (x: int, y: int)
Shape := Circle(radius: int) | Rectangle(width: int, height: int) | Empty

p := Point(x = 3, y = 4)
s := Circle(radius = 2)
```

A type with its own tuple or variants is its own type: a `Point` is not the tuple `(x: int, y: int)`. `Name := Other` only gives a type a second name, which works everywhere the first does. If `Other` has type parameters, `Name` has them too. A variant belongs to one type, so its name is used once per file.

A field can have a default, like a [parameter](functions.md#calls): with `Config := (port: int = 8080, host: str = "localhost")`, `Config(port = 80)` is enough, and so is `Config()`.

A type can contain itself: `Tree := Leaf | Node(Tree, int, Tree)`.

## Methods
A word of the language can be the name of a method, since it stands behind a dot: `o.or(0)`. A block after a type holds its functions. `self` is the value left of the dot.

```
Counter := (count: int) {
    new := () -> Counter { Counter(count = 0) }
    twice := (&self) -> int { self.count * 2 }
    add! := (&var self, by: int) { self.count = self.count + by }
}

demo := () -> int {
    var c := Counter.new()
    c.add!(4)
    c.twice()
}
```

| First parameter | The function | Its name |
|---|---|---|
| `&self` | reads it | plain |
| `&var self` | changes it | ends in `!` |
| `self` | takes it, so the caller no longer has it | plain |
| none | belongs to the type: `Counter.new()` | plain |

A field and a method of one type cannot share a name.

## Owning something
A type can have a function that runs when a value of it goes: at the end of the block that has it, when another value takes its place, or with what holds it.

```
Lock := (name: str, log: &List(str)) {
    drop! := (&var self) { self.name = "" }
}
```

`drop!` runs once for each value, so there is only ever one of it. It has no `copy()`, does not go into an `any`, and is not taken apart by a pattern. That also holds for whatever has one inside, except an `Rc`: its owners share the one value, and the last one drops it. `_ = lock` drops one early. Nothing is dropped when a program panics or calls `exit`, since the system takes back everything then.

### For a type that is there already
The name of a type and a block, without `:=`, gives it more functions. That works for every type, also for those of `core` and of other files (`shapes.Square { ... }`):

```
List(T: Ord) {
    least := (&self) -> Option(T) {
        self.len() == 0 => None
        var at := 0
        for i in 1..self.len() { if self[i] < self[at] { at = i } }
        Some(self[at].copy())
    }
}

smallest := () -> Option(int) { [3, 1, 2].least() }
```

- The brackets hold new names for the type parameters. A bound limits the block to types that fit it: `least` is there for a list of numbers and not for one of functions.
- For one filled-in type, give it a name first: `Words := List(str)`, then `Words { ... }`.
- In the file of the type such a function is like any other. From another file it is seen there and in every file that uses that one. When two of them give a type the same name, a call of it is refused.
- **Only what stands in the file of a type makes it fit an interface.** So all files agree on how two values compare.
- Private fields stay private.

## Type parameters
```
Pair(T) := (first: T, second: T)
Tree(T) := Leaf | Node(Tree(T), T, Tree(T))

swap(T) := (pair: Pair(T)) -> Pair(T) {
    Pair(a, b) := pair
    Pair(first = b, second = a)
}
```

They are never passed: a call works them out from its values and from what is expected of it.

Each match of types is a copy of its own, so no function or type may use itself with ever larger types, even if nothing uses it: `grow(T)` cannot call `grow([x])`, and `Nest(T) := End | More(Nest(List(T)))` is refused. The rule: draw an arrow from a type parameter to each parameter that is given a type with it inside, and call the arrow growing when that type is larger than the parameter alone. No cycle of arrows may have a growing one. Passing `T` on, swapping two parameters and a fixed type like `List(int)` are all fine. In a type only what a value holds counts, not what a function type or an `any` names.

## Interfaces
An interface names what a type can do. A type fits when it has those functions; nothing has to be declared. It is used in two ways: as a bound, `T: Area`, or as `any Area`. An interface can stand in another file, like every type: `T: shapes.Area`.

```
Area := interface { area: (&self) -> int }

Square := (side: int) { area := (&self) -> int { self.side * self.side } }
Disc := (radius: int) { area := (&self) -> int { 3 * self.radius * self.radius } }

// One type at a time, decided when compiling.
larger(T: Area) := (a: T, b: T) -> T { a.area() > b.area() => a, b }

// Different types together, decided when running.
total := (shapes: &List(any Area)) -> int {
    var sum := 0
    for s in shapes { sum = sum + s.area() }
    sum
}
```

`any Area` holds a value of any fitting type. A value becomes one where an `any` is expected. Inside an interface, `Self` is the fitting type. An interface that speaks of `Self` can only be a bound: behind `any` nobody knows which type stands there.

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
    var out: T = 0
    for one in all { out = out + one }
    out
}
```

An interface can have type parameters, and a bound fills them in: `Source(int)` gives numbers. A bound can also speak of the type parameters that stand before it. Then the call finds them out:

```
Source(T) := interface { next!: (&var self) -> Option(T) }

collect(T, I: Source(T)) := (from: I) -> List(T) {
    var rest := from
    var out: List(T) = []
    for x in &var rest { out.push!(x) }
    out
}
```

A type parameter of a type or an interface can have a default too: `Result(T = (), E = any Error)`. Those without one stand first. The type parameters of a function are inferred, so they have none.

Two interfaces of one bound can name the same function. That is one function, since a type has every name once, so a type fits both or neither.

There is no inheritance. To reuse a type, hold one as a field.
