# The snacc language

Every rule of the language, one topic to a page. The [tour](../tour.md) is shorter and comes first. This is what it looks like:

```
// A token of the source.
Token := Number(int) | Name(str) | End

digit := (c: u8) -> bool { '0' <= c and c <= '9' }

show := (token: Token) -> str {
    token is {
        Number(n) => "number {n}"
        Name(s)   => s
        End       => "end of file"
    }
}

// Reads the number starting at `from`. Gives its value and where it stops.
number := (source: str, from: int) -> Option((value: int, end: int)) {
    Some(first) := source.get(from) else => None
    not digit(first) => None

    mut value := 0
    mut at := from
    while source.get(at) is Some(c) and digit(c) {
        value = value * 10 + (c - '0')
        at = at + 1
    }
    Some((value = value, end = at))
}
```

| Page | Answers |
|---|---|
| [values](values.md) | definitions, variables, integers, floats, `str`, lists, tuples |
| [types](types.md) | records, variants, functions on types |
| [equality](equality.md) | a type's own `==` and `hash` |
| [control](control.md) | blocks, arms, `if`, `is`, `for`, `while`, leaving |
| [functions](functions.md) | functions, calls, functions without a name |
| [iterators](iterators.md) | `next`, loops over a type of your own, `@Steps` |
| [errors](errors.md) | what can fail: `Result`, `?`, saying more, `main` |
| [references](references.md) | moving, copying, `&`, `&mut`, `Rc` |
| [borrows](borrows.md) | what a call keeps, and how long a name stays borrowed |
| [views](views.md) | pieces of text and lists, without a copy |
| [interfaces](interfaces.md) | what a type can do, as a bound or behind `any` |
| [any](any.md) | one value of any type that fits: lending, copying, what it can hold |
| [generics](generics.md) | parameters that are types or values |
| [modules](modules.md) | files, `use`, `pub`, and who sees what |
| [system](system.md) | the outside world, and who may touch it |
| [compile](compile.md) | `@`: what is worked out while compiling |
| [reflection](reflection.md) | `T is`, `T.variants`: code that asks what a type is |
| [lanes](lanes.md) | `Simd(T, n)`: many numbers at once |
| [raw](raw.md) | memory by its address: the rules, and `--guard`, which finds what breaks them |
| [machine](machine.md) | how `+` is defined, and instructions of the CPU |
| [refusals](refusals.md) | how a program is refused or panics, and the codes |
| [syntax](syntax.md) | names, casing, lines, symbols, keywords, operators, grammar |

The names that every file has are in [core](../library/core.md).
