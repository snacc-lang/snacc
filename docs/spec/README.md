# The snacc language

Draft 2. The compiler in `compiler/` is written in it and compiles itself. `reference/` is a second implementation that the suite compares it with.

| File | Answers |
|---|---|
| [philosophy](philosophy.md) | What decides every close call |
| [string](string.md) | Names, casing, lines, symbols, keywords, operators, grammar |
| [values](values.md) | Definitions, variables, numbers, string, lists, tuples |
| [types](types.md) | Records, variants, functions on types, interfaces, type parameters |
| [control](control.md) | Blocks, arms, `if`, `is`, `for`, `while`, leaving |
| [errors](errors.md) | What can fail: `Result`, `?`, saying more, `main` |
| [functions](functions.md) | Functions, calls, `!`, surrounding names, the outside world |
| [references](references.md) | Moving, copying, `&`, `&var`, `Rc` |
| [testing](testing.md) | `test`, asserts, what a failed one says |
| [modules](modules.md) | Files, packages, conventions, the shape of the standard library |
| [library](library.md) | Every name that is there before you write anything |
| [std](std.md) | What comes with the compiler and is asked for |
| [system](system.md) | Files, programs, time and the rest of the world, and who may touch them |
| [machine](machine.md) | How `+` is defined |
| [refusals](refusals.md) | Every way a program is refused or panics, with its code |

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

    var value := 0
    var at := from
    while source.get(at) is Some(c) and digit(c) {
        value = value * 10 + (c - '0')
        at = at + 1
    }
    Some((value = value, end = at))
}
```
