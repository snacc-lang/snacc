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
Vector = (x: Int, y: Int) {
    add = (self, other: Vector) -> Vector { Vector(x = self.x + other.x, y = self.y + other.y) }
}
```

`a > b` is `b.less(&a)`, `a <= b` is `not b.less(&a)`, and `a >= b` is `not a.less(&b)`; both sides are still worked out left to right.

`==`, `and`, `or`, `not` and `is` are part of the language and not functions.

## Instructions are library data
The file `x86` describes each instruction once: its bytes, what it does and its cost. `Int`'s functions are written with them. The compiler has no list of its own, and another processor is another file.

## Rules
A rule says that one piece of code can replace another. Its parameters are `Int`, `Byte` or `Bool`, and its block holds one arm:

```
rule (a: Int) { bits.multiply(a, 8) => bits.shift_left(a, 3) }
```

- **A rule is a claim, and the claim is checked.** The build proves both sides equal for every input and refuses the rule otherwise. If one side stops the program, the other has to stop it the same way.
- What the search learns is written as ordinary rules in `learned.sn`, where you can read, compare and delete them.
- A rule changes size and speed, never what a program does.
