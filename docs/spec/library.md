# Library

These names come from `core`, which every file can see. Nothing else is there before you write it.

| Name | Meaning |
|---|---|
| `Int` `Byte` `Text` `List(T)` | see [values](values.md) |
| `Bool = True \| False` | the value of a condition |
| `Option(T) = Some(T) \| None` | something that may be missing |
| `Result(T, E) = Ok(T) \| Err(E)` | something that may fail, and why |
| `Shared(T)` | a value with several owners |
| `System` | what `main` is given |
| `Ordered` | interface: `less: (&self, other: &Self) -> Bool` |
| `Equal` | interface without functions: every type that `==` can compare fits it |
| `Alternatives` | interface without functions: every type of alternatives fits it |
| `Show` | interface: `text: (&self) -> Text` |
| `Never` | what a function gives that does not come back |
| `exit(code: Int) -> Never` | ends the program with a code from 0 to 255 |
| `stop(message: Text) -> Never` | ends it with 101 and a message, for what should not happen |
| `replace!(place: &var T, new: T) -> T` | puts `new` in the place and gives what was there, so that a part can be taken out of what is only lent |

| On | Functions |
|---|---|
| every type | `x.copy()` |
| `Shared(T)` | `s.value()`, a `&T` |
| `Int` | `n.text()`, `n.byte() -> Option(Byte)`, `n.less(&m)` |
| `Byte` | `c.text()` (as a number), `c.int()`, `c.less(&d)` |
| `Bool` | `b.text()` |
| `Text` | `t.text()`, `t.size()` in bytes, `t.get(i) -> Option(Byte)`, `t[i]`, `t.part(from, to)`, `t.bytes() -> List(Byte)`, `t.less(&u)` byte by byte |
| `List(T)` | `xs.size()`, `xs.get(i)`, `xs[i]`, `xs.push!(item)`, `xs.pop!() -> Option(T)`, `xs.swap!(one, other)`, `xs.pushed(item) -> List(T)`, which takes the list and gives it back one longer |
| `List(Byte)` | `xs.text() -> Text` |

A program that stops says why, and then where, on the standard error output:

```grammar
stopped: the result does not fit [number.overflow]
  main.sn:12:9 in total
  main.sn:30:5 in main
```

The first place is the operation that stopped, then each call that led there, up to `main`. A call whose function is written out where it is called is still listed. What happens inside `core` is not: the first place is the one that called it. Of more than fifteen places the first ten and the last five are listed, with the number of the others between them.

`xs.get(i)` follows "looking inside": it gives `Option(T)` when `T` is copied and `Option(&T)` when it moves. `t.part(from, to)` runs up to, not including, `to`, and stops the program outside the text. It copies its bytes, so a small part never keeps a large text in memory.

`bits` works on the 64 bits of an `Int`: `both` (and), `either` (or), `differ` (xor), `flip` (not), `shift_left`, `shift_right`, `add`, `subtract`, `multiply`. Results wrap around. `shift_right` fills with zeros. A shift outside 0 to 63 stops the program.

`bits.hash(&x)` gives one number for a value that `==` can compare, and `bits.which(&x)` says which alternative a value is, counted from 0 in the order of its type.

`System` has `out` and `error`, each with `print(text: Text)` and `write(bytes: &List(Byte))`, and `input` with `read() -> List(Byte)`. `arguments() -> List(Text)` is what follows the name of the program where it was started, and `clock()` counts nanoseconds from some moment before: only the difference of two means something. `environment(name) -> Option(Text)` is what the variable of that name was set to. `out.is_terminal()` and `error.is_terminal()` say whether a person is likely to read it, and not a file or another program.

`run(path, arguments: &List(Text)) -> Result(Int, Fault)` starts another program, waits for it and gives the number it ended with, 128 and the signal when one ended it. It reads and writes where this one does. The path is a path like any other: nothing is looked up in `PATH`.

## Files
`system.files` reaches files by their path, from the folder where the program was started or from the root:

| Function | Gives |
|---|---|
| `read(path)` | `Result(List(Byte), Fault)` |
| `write(path, bytes: &List(Byte))`, which makes the file or replaces what it held | `Result((), Fault)` |
| `list(path)`, sorted by name | `Result(List((name: Text, folder: Bool)), Fault)` |
| `move(path, to)`, in the place of a file that stood there, all at once | `Result((), Fault)` |
| `remove(path)`, a file or an empty folder | `Result((), Fault)` |
| `here()`, the folder where the program was started, from the root | `Result(Text, Fault)` |
| `make_folder(path)`, in a folder that is there | `Result((), Fault)` |
| `hold(bytes: &List(Byte))`, a file in memory that is gone when the program ends | `Result(Text, Fault)`, its path |
| `allow_running(path)`, so that the file can be started | `Result((), Fault)` |

A `Fault` says why it did not work: `path`, `is_missing()`, `is_denied()`, `why()` for people, and `text()`, which has the path in front. Nothing here stops the program.

```
settings = (system: &System) -> Result(Text, Fault) {
    system.files.read("settings") is {
        Ok(bytes) => Ok(bytes.text())
        Err(fault) and fault.is_missing() => Ok("")
        Err(fault) => Err(fault)
    }
}
```
