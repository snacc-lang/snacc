# The snacc language

Draft 2. The compiler in `compiler/` is written in it and compiles itself. `reference/` is a second implementation that the suite compares it with.

| File | Answers |
|---|---|
| [philosophy](philosophy.md) | What decides every close call |
| [text](text.md) | Names, casing, lines, symbols, keywords, operators, grammar |
| [values](values.md) | Definitions, variables, numbers, text, lists, groups |
| [types](types.md) | Records, alternatives, functions on types, interfaces, type parameters |
| [control](control.md) | Blocks, arms, `if`, `is`, `for`, `while`, leaving, `?` |
| [functions](functions.md) | Functions, calls, `!`, surrounding names, the outside world |
| [references](references.md) | Moving, copying, `&`, `&var`, `Shared` |
| [testing](testing.md) | `test`, claims, what a failed one says |
| [modules](modules.md) | Files, packages, conventions, the shape of the standard library |
| [library](library.md) | Every name that is there before you write anything |
| [std](std.md) | What comes with the compiler and is asked for |
| [machine](machine.md) | How `+` is defined, and what the search may learn |
| [refusals](refusals.md) | Every way a program is refused or stops, with its code |

```
// A token of the source.
Token = Number(Int) | Name(Text) | End

digit = (c: Byte) -> Bool { '0' <= c and c <= '9' }

show = (token: Token) -> Text {
    token is {
        Number(n) => "number {n}"
        Name(s)   => s
        End       => "end of file"
    }
}

// Reads the number starting at `from`. Gives its value and where it stops.
number = (source: Text, from: Int) -> Option((value: Int, stop: Int)) {
    Some(first) = source.get(from) else => None
    not digit(first) => None

    var value = 0
    var at = from
    while source.get(at) is Some(c) and digit(c) {
        value := value * 10 + (c - '0').int()
        at := at + 1
    }
    Some((value = value, stop = at))
}
```
