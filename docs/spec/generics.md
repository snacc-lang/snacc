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

Each match of types is a copy of its own, so no function or type may use itself with ever larger types, even if nothing uses it: `grow(T)` cannot call `grow([x])`, and `Nest(T) := End | More(Nest(List(T)))` is refused. Passing `T` on, swapping two parameters and a fixed type like `List(int)` are all fine.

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
- It is an integer or a variant of a type without fields. Between types it is written as a number, as a variant, or as a name for a number that is written out.
- Its type can be a parameter before it: `Ranged(T: Integer, least: T, most: T)` for `Ranged(u16, 1, 1024)`.
- It takes no memory, and `if @(p > 100)` decides with it what is written.

## Defaults
In a type the last parameters can have one: `Result(T = (), E = any Error)`, `Buffer(size: int = 4096)`. A function has none, since a call finds all of them out.

A parameter that a call leaves out counts as if its [default](functions.md#calls) were given, so a type parameter follows from it too:

```
Log := (lines: List(str)) {
    write!(F) := (&mut self, line: str, fields: F = "") { self.lines.push!("{line}{fields}") }
}
```

`log.write!("up")` makes `F` a `str`. The type of the default is the one it has on its own, so `[]` and `None` say too little for an `F`, and `b: T = 3` next to `a: T` is refused for a call with another `T`. A default that fits every `T`, like `[]` for a `List(T)`, leaves `T` to the other arguments. The fields of a type work the same way.
