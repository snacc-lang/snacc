# Down to the machine

## Operators are functions
A type of yours defines an operator like any function, with the sign as its name: `+` `-` `*` `/` `%` `+%` `-%` `*%` `<` `==`. So a method called `add` is only that. Without `pub` an operator is for its own file, like any method, except `==` and `<` of a type that others see: [modules](modules.md). Numbers have theirs too, except `%` of floats and the wrapping ones, so an interface can ask for them: `Add := interface { +: (self, Self) -> Self }`.

```
Vector := (x: int, y: int) {
    + := (self, other: Vector) -> Vector { Vector(x = self.x + other.x, y = self.y + other.y) }
}
```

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
1 passed, 0 failed
```

The other comparisons follow from `<`, so nobody defines them: `a > b` is `b < a`, `a <= b` is `not (b < a)`, and `a >= b` is `not (a < b)`. Both sides are still worked out left to right.

With one value in its brackets, `- := (self)` is the minus in `-x`, and with two the one in `a - b`. A type can have both.

`==` compares the parts of two values, unless their type has [`==` and `hash`](values.md#equality). `and`, `or`, `not` and `is` are part of the language and not functions.

## Instructions are library data
The compiler writes programs for Linux on two machines, `x86_64-linux` and `aarch64-linux`. Each has a directory of the compiler, `x86/` and `arm/`, that gives its instructions by their bytes. Nothing in the language depends on it: a program means the same on every target.

`snacc build --target aarch64-linux` makes a program for the other machine, and any `snacc` can make both. Without `--target` it is the machine that the compiler itself runs on.

`--level` lets a program use what newer CPUs have. The default is what every CPU of the target has.

| Target | Level | What it adds |
|---|---|---|
| `x86_64-linux` | `v1` | the default |
| | `v2` | SSE4.2, POPCNT |
| | `v3` | AVX2, BMI2: `Simd` works on 32 bytes at once |
| `aarch64-linux` | `v8` | the only one |

One function can have a copy for each level, and then the CPU chooses: [`@PerLevel`](lanes.md#for-each-level).

The levels are those of the x86-64 psABI. The result is the same at every level, to the last bit. So a multiplication and an addition never become one FMA, which rounds once instead of twice. A program asks the CPU at start, and ends with the code 101 and `machine.level.missing` when the CPU lacks something of its level.
