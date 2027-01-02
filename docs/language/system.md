# The outside world

A function can only touch what it is given. So its parameters tell you everything it can do to the world outside, like reading files or using the network. [Why](../design/isolation.md).

```parts
use std.fs
use std.io
use std.time

// Reads files, and cannot write any.
titles := (dir: &fs.Reader) -> Result(List(str)) {
    mut out: List(str) = []
    for one in dir.list(".")? {
        file := dir.read(one.name)?
        out.push(str.from(&file))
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

On a target [without an operating system](../guide/bare.md) `System` has one field, `machine`, and the same rules hold.

## Rights
- **A right only gets smaller.** `sys.fs.dir("notes")?` reaches what is below `notes`, and there is no way from it to what is above.
- So does the network: `sys.net.only(&["api.org:443"])?` reaches one place, and `sys.net.public()` nothing of this machine or the networks around it.
- **An interface hides the rest.** With a `&fs.Reader` you can read and nothing else, whatever is behind it: no [test](reflection.md#testing-which-type-it-is) finds out that it could also write. A string like `"{reader}"` shows the name of its type, and the fields of a type of yours that are not `priv`.
- **What is lent comes back.** A `&dir` is gone when the call returns. None of this can be copied, and if you hand over `dir` itself, you no longer have it. What was made from it, like `dir.dir(".")`, stays with whoever the signature lets keep it.
- **Nobody can make one.** The fields are private. `raw`, which reaches the machine, exists only in `core` and in the files of `std` that begin with `pub(...)`, and in [packages that the program allows](../tools/packages.md#rights).

**This doesn't limit the program as a whole.** A started program has every right of the user, and `sys.fs` comes close to that. A function can also run forever, panic, or end the program with `exit`, even reporting success. [What it does not promise](../design/isolation.md#what-it-does-not-promise).

## What `System` holds
Only `main` gets the one `System`, and nobody can make or copy it. Everything outside the program is a field of it:

| Field | Is | See |
|---|---|---|
| `stdin`, `stdout`, `stderr` | the streams | [std.io](../library/system/io.md) |
| `fs` | the directory from which every path leads anywhere | [std.fs](../library/system/fs.md) |
| `net` | other machines, and the ports of this one | [std.net](../library/network/net.md) |
| `clock`, `random` | time, and what nobody can know before | [std.time](../library/time/time.md#stdtime), [std.random](../library/numbers/random.md) |
| `process`, `env` | other programs, and the settings of the shell | [std.process](../library/system/process.md#stdprocess) |
| `signals` | what asks this program to end, such as Ctrl-C | [std.process](../library/system/signals.md) |
| `tasks` | many things that wait, at once | [std.tasks](../library/concurrency/tasks.md) |

It also has these functions:

| Call | Gives |
|---|---|
| `sys.args()` | a `List(str)` of the arguments after the program name |
| `sys.name()` | that name, without its directory |
| `sys.cwd()` | a `Result(str, io.Error)`: the directory the program was started in, from the root |
| `sys.cores()` | how many cores the program may use |
| `sys.memory()` | how many bytes this program and those it starts can still get, as an `Option(int)`: what the machine or its cgroup has left. `None` on macOS, in WebAssembly and without a system |
