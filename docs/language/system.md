# System

A function can touch what it is given, and nothing else. What it asks for in its parameters is therefore all that it can do:

```parts
use std.fs
use std.io
use std.time

// Reads files, and cannot write any.
titles := (dir: &fs.Reader) -> Result(List(str)) {
    mut out: List(str) = []
    for one in dir.list(".")? {
        file := dir.read(one.name)?
        out.push!(str.from(&file))
    }
    Ok(out)
}
// Tells the time, and has no files.
stamp := (clock: &time.Clock) -> int { clock.now() / time.second }

main := (sys: System) -> Result {
    notes := sys.fs.dir("notes")?
    sys.stdout.print("{titles(&notes)?.len()} notes at {stamp(&sys.clock)}")
    Ok(())
}
```

- **A right only gets smaller.** `sys.fs.dir("notes")?` reaches what is below `notes`. There is no way from it to what is above.
- **An interface hides the rest.** Whoever gets a `&fs.Reader` can read, whatever stands behind it, and cannot reach more of it. All that shows is the name of its type, in a string like `"{reader}"`.
- **What is lent comes back.** A `&dir` is gone when the call returns, since no reference outlives what it was lent to. Nothing here can be copied. Handing over `dir` itself gives it away for good.
- **Nobody makes one.** The fields are private, and `raw`, which reaches the machine, is there in `core` and in the files of `std` that begin with `pub(...)` only.

What this does not promise: a program that is started has every right of the user, and so nearly has `sys.fs`, since the settings of a shell are files too. A function can also run forever, panic or end the program with `exit`, even with success.

## System

Only `main` gets the one `System`. Nobody can make or copy one. Everything outside of the program is a field of it:

| Field | Is | See |
|---|---|---|
| `stdin`, `stdout`, `stderr` | the streams | [std.io](../library/system/io.md) |
| `fs` | the directory from which every path leads anywhere | [std.fs](../library/system/fs.md) |
| `net` | other machines | [std.net](../library/network/net.md) |
| `clock`, `random` | time, and what nobody can know before | [std.time](../library/time/time.md#stdtime), [std.random](../library/numbers/random.md) |
| `process`, `env` | other programs, and the settings of the shell | [std.process](../library/system/process.md#stdprocess) |
| `signals` | what asks this program to end, such as Ctrl-C | [std.process](../library/system/process.md#signals-to-this-program) |

`sys.args()` is a `List(str)` with what follows the name of the program where it was started. `sys.name()` is that name without its directory. `sys.cwd()` is a `Result(str, io.Error)`: the directory where that was, from the root. `sys.cores()` is how many cores the program may use.
