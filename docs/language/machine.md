# Down to the machine

How your own types get operators, which targets and CPU levels you can build for, and why the result is the same on all of them.

```
Vector := (x: int, y: int) {
    + := (self, other: Vector) -> Vector { Vector(x = self.x + other.x, y = self.y + other.y) }
}
```

## Operators are functions
A type of yours defines an operator like any function, with the sign as its name: `+` `-` `*` `/` `%` `+%` `-%` `*%` `<` `==`. A method called `add` is only that.

A type with all of them:

```
Hour := (n: int) {
    + := (self, other: Hour) -> Hour { Hour((self.n + other.n) % 24) }
    - := (self, other: Hour) -> Hour { self + -other }
    * := (self, times: int) -> Hour { Hour((self.n * times) % 24) }
    / := (self, other: Hour) -> int { self.n / other.n }
    % := (self, other: Hour) -> Hour { Hour(self.n % other.n) }
    - := (self) -> Hour { Hour((24 - self.n) % 24) }
    < := (&self, other: &Hour) -> bool { self.n < other.n }
    +% := (self, other: Hour) -> int { self.n +% other.n }
    -% := (self, other: Hour) -> int { self.n -% other.n }
    *% := (self, other: Hour) -> int { self.n *% other.n }
}
test "a clock" {
    (a, b) := (Hour(20), Hour(7))
    a + b == Hour(3)
    b - a == Hour(11)
    b * 4 == Hour(4)
    a / b == 2
    a % b == Hour(6)
    b < a and a >= b
    (a +% b, b -% a, a *% b) == (27, -13, 140)
}
main := () { }
```
```tests
✓ 1 passed
```

- With one parameter, `- := (self)` is the minus in `-x`, and with two the one in `a - b`. A type can have both.
- The other comparisons follow from `<`, so you don't define them: `a > b` is `b < a`, `a <= b` is `not (b < a)`, and `a >= b` is `not (a < b)`. Both sides are still evaluated left to right.
- `==` compares the parts of two values, unless the type has [its own `==` and `hash`](values.md#types-with-their-own-equality).
- `and`, `or`, `not` and `is` are part of the language and not functions.
- Without `pub` an operator is for its own file, like any method, except `==` and `<` of a type that others [see](modules.md#visibility).
- Numbers have these functions too, except `%` of floats and the wrapping ones, so an interface can ask for them: `Add := interface { +: (self, Self) -> Self }`.

## Targets and CPU levels
The compiler writes programs for Linux (`x86_64-linux`, `aarch64-linux`, and both with `-musl`), Windows (`x86_64-windows`), macOS (`x86_64-macos`, `aarch64-macos`) and [WebAssembly](../tools/wasm.md) (`wasm32-wasi`). Without an operating system there are `x86_64-none` and `aarch64-none`: [bare machines](../guide/bare.md). `snacc build --target aarch64-linux` makes a program for another one, and any `snacc` can make all of them. Without `--target` it builds for the machine it runs on.

`--level` lets a program use what newer CPUs have. The default is what every CPU of the target has.

| Target | Level | What it adds |
|---|---|---|
| `x86_64-...` | `v1` | the default |
| | `v2` | SSE4.2, POPCNT |
| | `v3` | AVX2, BMI2: `Simd` works on 32 bytes at once |
| `aarch64-...` | `v8` | the only one |

The levels are those of the x86-64 psABI. A program asks the CPU at start, and exits with 101 and `machine.level.missing` when the CPU lacks something of its level. One function can also have a copy for each level, and then the CPU chooses: [`@PerLevel`](lanes.md#for-each-level).

## Instructions are library data
Each target has a directory of the compiler, `x86/` and `arm/`, that gives its instructions by their bytes.

A program means the same on every target, and the result is the same at every level, to the last bit. So a multiplication and an addition never become one FMA, which rounds once instead of twice.
