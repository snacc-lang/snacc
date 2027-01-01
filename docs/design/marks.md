# Marks

Some signs in snacc are there for the reader. The compiler could work most of them out by itself.

```
Counter := (seen: int) {
    add := (&mut self) { self.seen += 1 }
}
raise := (count: &mut int) { count += 1 }
demo := () -> int {
    mut counter := Counter(0)
    counter.add()
    mut n := 1
    raise(&mut n)
    counter.seen + n
}
```

| Mark | Says |
|---|---|
| `mut` | what this name holds changes later |
| `&mut n` | this call may change `n` |
| `f()?` | the function can end here with an error |
| `xs.copy()` | this makes a second list, and costs what that costs |

So when you read a function and ask what can change, you look for `mut`.

## Why a method has no mark
`counter.add()` changes `counter`, and the call doesn't say so. It is said where the name is: only a `mut` name, or one behind a `&mut`, takes such a call, and the signature of `add` has its `&mut self`. A call on anything else is refused, and the refusal names the method. An editor that asks `snacc lsp` can show such calls in a way of their own.

Rust, Swift and Zig write the call like any other. Ruby and Julia end such names in `!` as a habit. snacc asked for that sign until 0.1 and gave it up: it stood on one call in nine, and readers took it for a macro or for "not".

## Why `mut` is on the name that changes
Most names never change, so the rare case is the one that is written out. If you add a `mut` that nothing needs, `snacc check` tells you.

## `:=` and `=`
`:` brings a new name, and `=` gives a value. `count := 1` is new, `count = 2` changes one that is there, and `count: u8 = 1` is new with its type. A misspelled name is then an error and no new variable. Fields, parameters and definitions of a file look the same, so there is one form to learn. It's the one from Jai and Odin.
