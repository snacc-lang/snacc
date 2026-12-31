# Generics

What stands in brackets behind a name is known while compiling. It is a type or a value.

## Types
```
Pair(T) := (first: T, second: T)
Tree(T) := Leaf | Node(Tree(T), T, Tree(T))

swap(T) := (pair: Pair(T)) -> Pair(T) {
    Pair(a, b) := pair
    Pair(first = b, second = a)
}
```

They are never passed: a call works them out from its values and from what is expected of it.

Every match of types gets its own copy, so nothing may use itself with ever larger types, even if nothing calls it that way: `grow(T)` cannot call `grow([x])`, and `Nest(T) := End | More(Nest(List(T)))` is refused. Passing `T` on, swapping two parameters and a fixed type like `List(int)` are all fine.

The rule behind it: a parameter leads to every parameter that is given a type with it inside, and that step grows when the type is larger than the parameter alone. No way that leads back to where it began may have a step that grows. In a type only what a value holds counts, not what a function type or an `any` names.

`T: Ord` asks for more of a type, see [bounds](interfaces.md). What a type is can also be [asked](reflection.md).

## Values
A lower case name with a type is a value:

```
Mod(p: int) := (n: int) {
    new := (n: int) -> Mod(p) { Mod(n % p) }
    plus := (&self, other: &Mod(p)) -> Mod(p) { Mod((self.n + other.n) % p) }
}

pow(p: int) := (x: Mod(p), n: int) -> Mod(p) {
    mut out: Mod(p) = Mod(1)
    for _ in 0..n { out = Mod((out.n * x.n) % p) }
    out
}

hour: Mod(24) = Mod.new(30)
```

- `Mod(7)` and `Mod(24)` are two types, so nobody adds one to the other. `pow` finds out `p` like it would a type, and uses it like any name.
- It is an integer or a variant of a type without fields. Between types it is written as a number, as a variant, as a constant of a file, or as a [sum](#sums) of those.
- Its type can be a parameter before it: `Ranged(T: Integer, least: T, most: T)` for `Ranged(u16, 1, 1024)`.
- It takes no memory, and `if @(p > 100)` decides with it what is written.

## Sums
Between types, integers are worked out with `+ - * / %`:

```test
Grid(w: int, h: int) := (cells: Array(int, w * h)) {
    turned := (&self) -> Grid(h, w) {
        mut out: Array(int, h * w) = Array.repeat(0)
        for x in 0..w { for y in 0..h { out[x * h + y] = self.cells[y * w + x] } }
        Grid(out)
    }
}
side := 2 + 1
test "turned" {
    g: Grid(side, 2) = Grid([1, 2, 3, 4, 5, 6])
    g.turned() == Grid([1, 4, 2, 5, 3, 6])
}
```

- In generic code two of them are one type when they are written the same: `w * h` is not `h * w`, and `n * 2` is not `n + n`. Once the numbers are known only they count: `Array(int, 2 * 3)` is `Array(int, 6)`.
- A sum says nothing about its names. `f(n: int) := (a: Array(int, n * 2))` needs `n` from somewhere else: alone in another parameter, or in the type of the result that is expected.
- Whoever gives something else hears both numbers: "`n * 2` is 6 here, not 8".
- A result that its type does not have, like `n - 1` for a `u8` of 0, and a division by 0 are refused where the numbers are known.
- A constant of a file counts by its number, whatever type it has: `size := 4 * 1024`. One that a call gives cannot stand there, since types are checked before any code runs.
- `f(n)` cannot use `f(n - 1)`, as nothing may use itself with ever larger types.

## Defaults
In a type the last parameters can have one: `Result(T = (), E = any Error)`, `Buffer(size: int = 4096)`. A function has none, since a call finds all of them out.

A parameter that a call leaves out counts as if its [default](functions.md#calls) were given, so a type parameter follows from it too:

```
Log := (lines: List(str)) {
    write!(F) := (&mut self, line: str, fields: F = "") { self.lines.push!("{line}{fields}") }
}
```

`log.write!("up")` makes `F` a `str`. A default has the type it has on its own. So `[]` and `None` say too little for an `F`, and `b: T = 3` is refused next to `a: T` when `T` is another type. A default that fits every `T`, like `[]` for a `List(T)`, leaves `T` to the other arguments. The fields of a type work the same way.
