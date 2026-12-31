# Types

## Records and variants
```
Point := (x: int, y: int)
Shape := Circle(radius: int) | Rectangle(width: int, height: int) | Empty

p := Point(x = 3, y = 4)
s := Circle(radius = 2)
```

A type with its own tuple or variants is its own type: a `Point` is not the tuple `(x: int, y: int)`. `Name := Other` only gives a type a second name, which works everywhere the first does. If `Other` has type parameters, `Name` has them too.

The type of a function can have a name as well. It is that type and no new one, so any function or closure with these parameters fits, and it can have type parameters of its own, without bounds:
```
Step := (&mut int, int) -> bool
Keep(T) := (&T) -> bool
```

A variant belongs to its type: `Shape.Circle`. The type can be left out while only one type of the file has a variant of that name, and nothing else is called so. From another file that is `shapes.Circle`, or `shapes.Shape.Circle`.

A pattern knows the type it is matched against, so a variant needs only its name, whatever file it comes from and whatever other types share it: `value is { Null => .., String(s) => .. }` for a `json.Value`.

```
Light := Red | Green
Paint := Red(int) | Blank

stop := Light.Red
wall := Paint.Red(3)
none := Blank
```

A field can have a default, like a [parameter](functions.md#calls): with `Config := (port: int = 8080, host: str = "localhost")`, `Config(port = 80)` is enough, and so is `Config()`.

A type can contain itself: `Tree := Leaf | Node(Tree, int, Tree)`. It has to have a value that can be made without one of its own first, so `Chain := (next: Chain)` is refused.

How a value stands in memory is up to the compiler, which puts small parts together: `(a: u8, n: int, b: bool)` takes 16 bytes and a list of variants without parts one byte for each. The order of the fields changes nothing.

## Leaving the type out
Where a type is expected it need not be repeated. That is behind `name: Type =`, in an argument, a field, an item, and in what a function returns.

```
Point := (x: int, y: int)
Light := Red | Green

start: Point = (x = 3, y = 4)
row: Simd(f32, 4) = [1, 2, 3, 4]
zeros: Array(u8, 16) = .repeat(0)
light: Light = .Red
```

| Written | Means |
|---|---|
| `.name`, `.Variant(..)` | `Type.name`, `Type.Variant(..)` |
| `(..)` | `Type(..)`, for a record |
| `[..]` | `Type([..])`, for a record whose only field is a list or an array |

Nothing else converts: `3` is never a `Meters`. Private fields stay private. A line that begins with a dot continues the one before.

## Methods
A word of the language can be the name of a method, since it stands behind a dot: `o.or(0)`. A block after a type holds its functions. `self` is the value left of the dot.

```
Counter := (count: int) {
    new := () -> Counter { Counter(count = 0) }
    twice := (&self) -> int { self.count * 2 }
    add! := (&mut self, by: int) { self.count = self.count + by }
}

demo := () -> int {
    mut c := Counter.new()
    c.add!(4)
    c.twice()
}
```

| First parameter | The function | Its name |
|---|---|---|
| `&self` | reads it | plain |
| `&mut self` | changes it | ends in `!` |
| `self` | takes it, so the caller no longer has it | plain |
| none | belongs to the type: `Counter.new()` | plain |

A field and a method of one type cannot share a name.

## Owning something
A type can have a function that runs when a value of it goes: at the end of the block that has it, when another value takes its place, or with what holds it.

```
Lock := (name: str, log: &List(str)) {
    drop! := (&mut self) { self.name = "" }
}
```

`drop!` runs once for each value, so there is only ever one of it. It has no `copy()` and does not go into an `any`, and neither does whatever has one inside, except an `Rc`: its owners share the one value, and the last one drops it. A pattern does not take it apart, but it can take one out of what holds it, as in `Some(file) := found`. What a function or a block owns goes when it is left, on every way out, and what came last goes first. `_ = lock` drops one early. Nothing is dropped when a program panics, calls `exit` or fails a test, since the system takes back everything then. So what a `drop!` can still look at, through a reference in its value, has to be made before the name that holds the value. When a `drop!` panics itself, the trace names where the value was held: the name or the parameter that had it, or the call that gave it to nobody.

Nobody calls `drop!` by name, and the same goes for `==` and `hash`. So whoever makes a value of a type with parameters uses them: `Own(File)` is refused where it is made, since the `drop!` of `Own` copies its `T`, and a `File` cannot be copied.

### For a type that is there already
The name of a type and a block, without `:=`, gives it more functions. That works for every type, also for those of `core` and of other files (`shapes.Square { ... }`):

```
List(T: Ord) {
    least := (&self) -> Option(T) {
        self.len() == 0 => None
        mut at := 0
        for i in 1..self.len() { if self[i] < self[at] { at = i } }
        Some(self[at].copy())
    }
}

smallest := () -> Option(int) { [3, 1, 2].least() }
```

- The brackets hold new names for the type parameters. A bound limits the block to types that fit it: `min` is there for a list of numbers and not for one of functions. A `str` of such a block is not there for the other types, so core shows them. `drop!` asks nothing that the type does not ask.
- For one filled-in type, give it a name first: `Words := List(str)`, then `Words { ... }`.
- In the file of the type such a function is like any other. From another file it is seen there and in every file that uses that one. When two of them give a type the same name, a call of it is refused. An [interface](interfaces.md) counts it wherever the file that asks sees it, or the file of the interface does. A type has one function of a name for all interfaces, so two files that choose different ones are refused. `==`, `<`, `hash`, `str` and `drop!` only come from the file of the type.
- **Only what stands in the file of a type makes it fit an interface.** So all files agree on how two values compare.
- Private fields stay private.

Types and functions can have [type parameters](generics.md): `Pair(T) := (first: T, second: T)`.
