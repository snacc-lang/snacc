# Generics

Parameters in brackets after a name are known at compile time. Each is a type or a value.

```
Pair(T) := (first: T, second: T)
Tree(T) := Leaf | Node(Tree(T), T, Tree(T))

swap(T) := (pair: Pair(T)) -> Pair(T) {
    Pair(a, b) := pair
    Pair(first = b, second = a)
}
```

## Type parameters
You never pass them. A call works them out from its arguments and from what is expected of its result.

`T: Ord` asks more of a type, see [bounds](interfaces.md#bounds). Code can also [ask which type](reflection.md) it was given.

## Recursion with growing types
Every combination of types gets its own copy of the code. So nothing may use itself with ever larger types, even if nothing calls it that way: `grow(T)` can't call `grow([x])`, and `Nest(T) := End | More(Nest(List(T)))` is refused. Passing `T` on, swapping two parameters and a fixed type like `List(int)` are all fine.

The exact rule: a parameter leads to every parameter that is given a type with it inside, and that step grows when the type is larger than the parameter alone. No path that leads back to where it began may have a growing step. In a type only what a value holds counts, not what a function type or an `any` names.

## Values
A lower case name with a type is a value parameter:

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

- `Mod(7)` and `Mod(24)` are two types, so you can't add one to the other.
- `pow` works out `p` like a type, and uses it like any name.
- A value is an integer or a variant of a type without fields. Between types you write it as a number, a variant, a constant of a file, or a [sum](#sums) of those.
- Its type can be a parameter before it: `Ranged(T: Integer, least: T, most: T)` for `Ranged(u16, 1, 1024)`.
- It takes no memory, and `if @(p > 100)` decides with it which code is compiled.

## Sums
Between types, you can calculate with integers using `+ - * / %`:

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

- In generic code two sums are one type when they are written the same: `w * h` is not `h * w`, and `n * 2` is not `n + n`. Once the numbers are known only they count: `Array(int, 2 * 3)` is `Array(int, 6)`.
- A sum tells nothing about its names. `f(n: int) := (a: Array(int, n * 2))` needs `n` from somewhere else: alone in another parameter, or in the expected result type.
- If you pass something else, the refusal shows both numbers: "`n * 2` is 6 here, not 8".
- A result that doesn't fit its type, like `n - 1` for a `u8` of 0, and a division by 0 are refused where the numbers are known.
- A constant of a file counts by its number, whatever its type: `size := 4 * 1024`. One that comes from a call can't be used, since types are checked before any code runs.
- `f(n)` can't use `f(n - 1)`, as nothing may use itself with ever larger types.

## Defaults
The last parameters of a type or an interface can have defaults: `Result(T = (), E = any Error)`, `Buffer(size: int = 4096)`. A function has none, since a call works all of them out.

When a call leaves out an argument, its [default value](functions.md#default-values) counts as if you had passed it, so a type parameter can follow from it:

```
Log := (lines: List(str)) {
    write(F) := (&mut self, line: str, fields: F = "") { self.lines.push("{line}{fields}") }
}
```

- `log.write("up")` makes `F` a `str`.
- A default has the type it has on its own. So `[]` and `None` say too little for an `F`.
- `b: T = 3` is refused next to `a: T` when `T` is another type.
- A default that fits every `T`, like `[]` for a `List(T)`, leaves `T` to the other arguments.
- The fields of a type work the same way.

## What is known without an annotation
Types come from the arguments, and from the type that is expected of the result. That also goes through methods and operators: what a method is called on gets its type from what is wanted of the method, when both are the same type with other parameters.

Where an argument says one number and the wanted result another, the call is refused, since `add(a, a)` with two `u8` wraps elsewhere than with two `int`. Write `add(int(a), a)` to work with `int`, or `int(add(a, a))` to widen only the result.

```
low := (v: Simd(u32, 4)) -> Simd(u32, 4) { v +% Simd.splat(1).shl(2) }
```

It doesn't go through a result that is a parameter alone. `Some(3).or(4)` is an `int` also where a `u8` is expected, since a smaller number could have become a larger one on its way. Write `3` with its type there: `Some(u8(3)).or(4)`.

A function with type parameters stands outside of functions. In a block a function is one value, and not one for each type.
