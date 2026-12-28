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

`System` has `stdout` and `stderr`, each with `print(text: str)` and `write(bytes: &List(u8))`, and `stdin` with `read() -> List(u8)`. `args() -> List(str)` is what follows the name of the program where it was started, and `clock()` counts nanoseconds from some moment before: only the difference of two means something. `env(name) -> Option(str)` is what the variable of that name was set to. `stdout.is_tty()` and `stderr.is_tty()` say whether a person is likely to read it, and not a file or another program.

`run(path, arguments: &List(str)) -> Result(int, IoError)` starts another program, waits for it and gives the number it ended with, 128 and the signal when one ended it. It reads and writes where this one does. The path is a path like any other: nothing is looked up in `PATH`.

## Files
`sys.fs` reaches files by their path, from the directory where the program was started or from the root:

| Function | Gives |
|---|---|
| `read(path)` | `Result(List(u8), IoError)` |
| `write(path, bytes: &List(u8))`, which makes the file or replaces what it held | `Result((), IoError)` |
| `list(path)`, sorted by name | `Result(List((name: str, dir: bool)), IoError)` |
| `move(path, to)`, in the place of a file that stood there, all at once | `Result((), IoError)` |
| `remove(path)`, a file or an empty directory | `Result((), IoError)` |
| `here()`, the directory where the program was started, from the root | `Result(str, IoError)` |
| `make_dir(path)`, in a directory that is there | `Result((), IoError)` |
| `hold(bytes: &List(u8))`, a file in memory that is gone when the program ends | `Result(str, IoError)`, its path |
| `allow_running(path)`, so that the file can be started | `Result((), IoError)` |

An `IoError` says why it did not work: `path`, `is_missing()`, `is_denied()`, `why()` for people, and `str()`, which has the path in front. Nothing here panics.

```
settings := (sys: &System) -> Result(str, IoError) {
    sys.fs.read("settings") is {
        Ok(bytes) => Ok(bytes.str())
        Err(fault) and fault.is_missing() => Ok("")
        Err(fault) => Err(fault)
    }
}
```
