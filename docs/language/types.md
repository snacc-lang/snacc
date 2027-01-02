# Types

Define your own types: records, which hold several fields, and variants, which are one of several cases. A block after a type adds functions to it.

```
Point := (x: int, y: int)
Shape := Circle(radius: int) | Rectangle(width: int, height: int) | Empty

p := Point(x = 3, y = 4)
s := Circle(radius = 2)
```

## Records and variants
A type with its own fields or variants is a type of its own: a `Point` is not the tuple `(x: int, y: int)`. A variant type has two variants or more. To hold one thing, use a record.

A field can have a default, like a [parameter](functions.md#default-values): with `Config := (port: int = 8080, host: str = "localhost")`, `Config(port = 80)` is enough, and so is `Config()`.

A type can contain itself: `Tree := Leaf | Node(Tree, int, Tree)`. Some value of it must be possible without already having one, so `Chain := (next: Chain)` is refused.

The compiler decides the memory layout and packs small parts together: `(a: u8, n: int, b: bool)` takes 16 bytes, and a list of variants without fields takes one byte per item. The order of the fields changes nothing.

A value that is stored inline takes at most 16 MiB, and an `Array` at most 1 MiB. What is larger goes into a `List`.

## Other names for a type
`Name := Other` gives a type a second name, which works everywhere the first does, and has the same type parameters. It can also have its own, which stand on the right side. They take no bounds: what stands there asks for them.

```
Step := (&mut int, int) -> bool
Keep(T) := (&T) -> bool
Reply(T) := Result(T, str)
```

It is only a name, so a `Reply(int)` is a `Result(int, str)`, and any function with these parameters fits a `Step`. `Metres := f64` is such a name too, and `Metres := (value: f64)` a type of its own. `Metres := (f64)` could be meant as either, so it is refused.

## Naming a variant
A variant belongs to its type: `Shape.Circle`. You can leave the type out while only one type of the file has a variant of that name, and nothing else is called that. From another file it is `shapes.Circle` or `shapes.Shape.Circle`.

```
Light := Red | Green
Paint := Red(int) | Blank

stop := Light.Red
wall := Paint.Red(3)
none := Blank
```

A pattern knows the type it is matched against, so it needs only the variant's name, whatever file the type is from and whatever other types share the name: `value is { Null => .., String(s) => .. }` for a `json.Value`.

## Leaving the type out
Where a type is expected you don't have to repeat it. That is after `name: Type =`, in an argument, a field, an item, and in what a function returns.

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
`self` is the value left of the dot.

```
Counter := (count: int) {
    new := () -> Counter { Counter(count = 0) }
    twice := (&self) -> int { self.count * 2 }
    add := (&mut self, by: int) { self.count = self.count + by }
}

demo := () -> int {
    mut c := Counter.new()
    c.add(4)
    c.twice()
}
```

| First parameter | The function |
|---|---|
| `&self` | reads the value |
| `&mut self` | changes it, so the value has to be in a `mut`, or behind a `&mut` |
| `self` | takes it, so the caller no longer has it |
| none | belongs to the type: `Counter.new()` |

A field and a method of one type can't share a name. A keyword can be a method name, since it follows a dot: `o.or(0)`.

## Owning something
A type can have a function that runs when a value of it goes away: at the end of the block that has it, when another value takes its place, or together with whatever holds it.

```
Lock := (name: str, log: &List(str)) {
    drop := (&mut self) { self.name = "" }
}
```

`drop` runs once per value, so a value that has one is never duplicated:

- It has no `copy()`, and the same goes for anything that holds one and for an `any` [whose interface does not ask for `copy`](interfaces.md#any). An `Rc` is the exception: its owners share the value, and the last one drops it.
- A pattern can't take it apart, but can take it out of what holds it, as in `Some(file) := found`.

When it runs:

- What a function or block owns is dropped when you leave it, by any way out, last first.
- `_ = lock` drops one early.
- **Nothing is dropped when a program panics, calls `exit` or fails a test.** The system takes everything back then.
- What a `drop` can still look at, through a reference in its value, has to be defined before the name that holds the value.
- When `drop` itself panics, the trace names where the value was: the name or parameter that had it, or the call whose result nobody took.

You never call `drop` by name, and the same goes for `==` and `hash`. So making a value of a generic type counts as using them: `Own(File)` is refused where it is made if the `drop` of `Own` copies its `T`, since a `File` can't be copied.

## Adding functions to an existing type
The name of a type and a block, without `:=`, adds functions to it. This works for every type, also for those of `core` and of other files (`shapes.Square { ... }`):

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

- The brackets hold new names for the type parameters. A bound limits the block to the types that fit it: `least` exists for a list of numbers and not for a list of functions. A `str` in such a block exists only for those types too, and the others are shown as [core](../library/core.md#every-value-as-a-string) shows them.
- A block with `drop` can't ask more of the parameters than the type does.
- For one filled-in type, give it a name first: `Words := List(str)`, then `Words { ... }`.
- **Only functions in the file of a type make it fit `==`, `<`, `hash`, `str` and `drop`.** A program cannot add a `str` to a type of `core` or `std`, since strings would not use it.
- Private fields stay private.

Who sees an added function:

- In the file of the type it's like any other.
- From another file it is visible there and in every file that uses that one. If two of them add the same name to a type, a call of it is refused.
- An [interface](interfaces.md) counts it if the file that asks can see it, or the file of the interface can. A type has one function per name for all interfaces, so two files that would choose different ones are refused.

Types and functions can have [type parameters](generics.md): `Pair(T) := (first: T, second: T)`.
