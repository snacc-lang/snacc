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
The file `x86` of the compiler gives each instruction once, by its bytes. Only x86-64 Linux is supported. The generator still names x86 instructions in many places, and `core` holds the numbers of the Linux calls, so another processor or system needs both split off first.

## Rules
A rule says that one piece of code can replace another. Its parameters are `Int`, `Byte` or `Bool`, and its block holds one arm:

```
rule (a: Int) { bits.multiply(a, 8) => bits.shift_left(a, 3) }
```

- **A rule is a claim, and the claim is checked.** The build proves both sides equal for every input and refuses the rule otherwise. If one side stops the program, the other has to stop it the same way.
- A rule replaces what has the shape of its left side. Every value it stands for but the first has to be a name or a number, so the order in which things happen stays the same.
- The search has rules of its own about machine code. A solver proves each of them, and they stand in `learned.sn` of the compiler.
- A rule changes size and speed, never what a program does.
