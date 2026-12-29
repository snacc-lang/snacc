# Down to the machine

## Operators are functions
`a + b` calls `add` on `a`. A type of yours gets the operator by having the function.

| Operator | Function | Operator | Function |
|---|---|---|---|
| `+` | `add` | `/` | `divide` |
| `-` | `subtract` | `%` | `remainder` |
| `*` | `multiply` | `-x` | `negate` |
| `<` `<=` `>` `>=` | `less` | | |

```
Vector := (x: int, y: int) {
    add := (self, other: Vector) -> Vector { Vector(x = self.x + other.x, y = self.y + other.y) }
}
```

`a > b` is `b.less(&a)`, `a <= b` is `not b.less(&a)`, and `a >= b` is `not a.less(&b)`; both sides are still worked out left to right.

`==`, `and`, `or`, `not` and `is` are part of the language and not functions.

## Instructions are library data
The compiler writes programs for Linux on two machines, `x86_64-linux` and `aarch64-linux`. Each has a directory of the compiler, `x86/` and `arm/`, that gives its instructions by their bytes. Nothing in the language depends on it: a program means the same on every target.

`snacc build --target aarch64-linux` makes a program for the other machine, and any `snacc` can make both. Without `--target` it is the machine that the compiler itself runs on.
