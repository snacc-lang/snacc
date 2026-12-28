# Library

These names come from `core`, which every file can see. Nothing else is there before you write it.

| Name | Meaning |
|---|---|
| `int`, `i8` to `i64`, `u8` to `u64`, `str`, `List(T)` | see [values](values.md) |
| `bool := True \| False` | the value of a condition |
| `Option(T) := Some(T) \| None` | something that may be missing |
| `Result(T = (), E = any Error) := Ok(T) \| Err(E)` | something that may fail, and why: [errors](errors.md) |
| `Rc(T)` | a value with several owners |
| `System` | what `main` is given |
| `Ord` | interface: `less: (&self, other: &Self) -> bool` |
| `Eq` | interface without functions: every type that `==` can compare fits it |
| `Enum` | interface without functions: every type of variants fits it |
| `Integer` | interface without functions: every type of [integers](values.md#integers) fits it, and what is bound by it counts and compares like one |
| `Show` | interface: `str: (&self) -> str` |
| `Error` | interface: `str: (&self) -> str` |
| `Never` | what a function gives that does not come back |
| `exit(code: int) -> Never` | ends the program with a code from 0 to 255 |
| `panic(message: str) -> Never` | ends it with 101 and a message, for what should not happen |
| `replace(place: &var T, new: T) -> T` | puts `new` in the place and gives what was there, so that a field can be taken out of what is only borrowed |

| On | Functions |
|---|---|
| every type | `x.copy()`, unless it has a [`drop!`](types.md#owning-something) |
| `Rc(T)` | `s.value()`, a `&T` |
| every integer | `n.str()`, `n.less(&m)`, and on the type `u16.from(n)`, `u16.truncate(n)`, `u16.least()`, `u16.most()` |
| `bool` | `b.str()` |
| `Option(T)`, `Result(T, E)` | [`or`, `map`, `map_err`, `context`, `ok`, `ok_or`](errors.md#handling-one) |
| `str` | `t.str()`, `t.len()` in bytes, `t.get(i) -> Option(u8)`, `t[i]`, `t.slice(from, to)`, `t.bytes() -> List(u8)`, `t.less(&u)` byte by byte |
| `List(T)` | `xs.len()`, `xs.get(i)`, `xs[i]`, `xs.push!(item)`, `xs.pop!() -> Option(T)`, `xs.swap!(one, other)`, `xs.pushed(item) -> List(T)`, which takes the list and gives it back one longer |
| `List(u8)` | `xs.str() -> str` |

A program that panics says why, and then where, on the standard error output:

```grammar
panic: integer overflow [number.overflow]
  main.sn:12:9 in total
  main.sn:30:5 in main
```

The first place is the operation that panicked, then each call that led there, up to `main`. A call whose function is written out where it is called is still listed. What happens inside `core` is not: the first place is the one that called it. Of more than fifteen places the first ten and the last five are listed, with the number of the others between them.

`xs.get(i)` follows "looking inside": it gives `Option(T)` when `T` is copied and `Option(&T)` when it moves. `t.slice(from, to)` runs up to, not including, `to`, and panics outside the string. It copies its bytes, so a small piece never keeps a large string in memory.

`bits` works on the bits of any integer, and gives the same type: `both` (and), `either` (or), `differ` (xor), `flip` (not), `shift_left`, `shift_right`, which fills with zeros. A shift below 0, or by as many bits as there are, panics.

`bits.hash(&x)` gives one number for a value that `==` can compare, and `bits.which(&x)` says which variant a value is, counted from 0 in the order of its type.

## System
Only `main` gets the one `System`. Nobody can make or copy one. Everything outside of the program is a field of it:

| Field | Is | See |
|---|---|---|
| `stdin`, `stdout`, `stderr` | the streams | [std.io](system.md#stdio) |
| `fs` | the directory from which every path leads anywhere | [std.fs](system.md#stdfs) |
| `net` | other machines | [std.net](system.md#stdnet) |
| `clock`, `random` | time, and what nobody can know before | [std.time](system.md#stdtime), [std.random](system.md#stdrandom) |
| `process`, `env` | other programs, and the settings of the shell | [std.process](system.md#stdprocess) |

`args() -> List(str)` is what follows the name of the program where it was started, and `cwd() -> Result(str, io.Error)` the directory where that was, from the root.

`xs.reserve!(more)` makes room in a list for so many more items, and `xs.extend!(&other)` adds a copy of every item of another one.
