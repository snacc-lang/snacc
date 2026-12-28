# Types

## Records and alternatives
```
Point = (x: Int, y: Int)
Shape = Circle(radius: Int) | Rectangle(width: Int, height: Int) | Empty

p = Point(x = 3, y = 4)
s = Circle(radius = 2)
```

A type with its own group or alternatives is its own type: a `Point` is not the group `(x: Int, y: Int)`. `Name = Other` only gives a type a second name, which works everywhere the first does. If `Other` has type parameters, `Name` has them too. An alternative belongs to one type, so its name is used once per file.

A type can contain itself: `Tree = Leaf | Node(Tree, Int, Tree)`.

## Functions on a type
A block after a type holds its functions. `self` is the value left of the dot.

```
Counter = (count: Int) {
    new = () -> Counter { Counter(count = 0) }
    twice = (&self) -> Int { self.count * 2 }
    add! = (&var self, by: Int) { self.count := self.count + by }
}

demo = () -> Int {
    var c = Counter.new()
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

A part and a function of one type cannot share a name.

### For a type that is there already
The name of a type and a block, without `=`, gives it more functions. That works for every type, also for those of `core` and of other files (`shapes.Square { ... }`):

```
List(T: Ordered) {
    least = (&self) -> Option(T) {
        self.size() == 0 => None
        var at = 0
        for i in 1..self.size() { if self[i] < self[at] { at := i } }
        Some(self[at].copy())
    }
}

smallest = () -> Option(Int) { [3, 1, 2].least() }
```

- The brackets hold new names for the type parameters. A bound limits the block to types that fit it: `least` is there for a list of numbers and not for one of functions.
- For one filled-in type, give it a name first: `Words = List(Text)`, then `Words { ... }`.
- In the file of the type such a function is like any other. From another file it is seen there and in every file that uses that one. When two of them give a type the same name, a call of it is refused.
- **Only what stands in the file of a type makes it fit an interface.** So all files agree on how two values compare.
- Private parts stay private.

## Type parameters
```
Pair(T) = (first: T, second: T)
Tree(T) = Leaf | Node(Tree(T), T, Tree(T))

swap(T) = (pair: Pair(T)) -> Pair(T) {
    Pair(a, b) = pair
    Pair(first = b, second = a)
}
```

They are never passed: a call works them out from its values and from what is expected of it.

Each choice of types is a copy of its own, so no function or type may use itself with ever larger types, even if nothing uses it: `grow(T)` cannot call `grow([x])`, and `Nest(T) = End | More(Nest(List(T)))` is refused. The rule: draw an arrow from a type parameter to each parameter that is given a type with it inside, and call the arrow growing when that type is larger than the parameter alone. No cycle of arrows may have a growing one. Passing `T` on, swapping two parameters and a fixed type like `List(Int)` are all fine. In a type only what a value holds counts, not what a function type or an `any` names.

## Interfaces
An interface names what a type can do. A type fits when it has those functions; nothing has to be declared. It is used in two ways: as a bound, `T: Area`, or as `any Area`. An interface can stand in another file, like every type: `T: shapes.Area`.

```
Area = interface { area: (&self) -> Int }

Square = (side: Int) { area = (&self) -> Int { self.side * self.side } }
Disc = (radius: Int) { area = (&self) -> Int { 3 * self.radius * self.radius } }

// One type at a time, decided when compiling.
larger(T: Area) = (a: T, b: T) -> T { a.area() > b.area() => a, b }

// Different types together, decided when running.
total = (shapes: &List(any Area)) -> Int {
    var sum = 0
    for s in shapes { sum := sum + s.area() }
    sum
}
```

`any Area` holds a value of any fitting type. A value becomes one where an `any` is expected. Inside an interface, `Self` is the fitting type. An interface that speaks of `Self` can only be a bound: behind `any` nobody knows which type stands there.

Without a bound a function can move, keep, copy and point at a `T`, and nothing more: `twice(T) = (x: &T) -> (T, T) { (x.copy(), x.copy()) }`. A bound says what else it can do, and `+` joins several:

```
largest(T: Ordered + Show) = (a: T, b: T) -> Text { a < b => b.text(), a.text() }
```

An interface can have type parameters, and a bound fills them in: `Source(Int)` gives numbers. A bound can also speak of the type parameters that stand before it. Then the call finds them out:

```
Source(T) = interface { next!: (&var self) -> Option(T) }

collect(T, I: Source(T)) = (from: I) -> List(T) {
    var rest = from
    var out: List(T) = []
    for x in &var rest { out.push!(x) }
    out
}
```

Two interfaces of one bound can name the same function. That is one function, since a type has every name once, so a type fits both or neither.

There is no inheritance. To reuse a type, hold one as a part.
