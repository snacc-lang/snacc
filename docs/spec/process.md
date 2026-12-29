# Programs

`sys.process` is the right to start other programs, see [system](system.md), and `sys.env` has the variables around this one. A program that was started without some of its streams has nothing to read there, and what it prints is lost.

## std.process
| Function | Gives |
|---|---|
| `sys.process.program(name)` | `Result(Program, io.Error)`: the one that a shell finds under a name without `/`, or `one` at a path, which is looked up when it starts, from the directory where it starts |
| `sys.process.from_bytes(name, image: &List(u8))` | the same, for a program without a file |
| `one.run(args: &List(str), how = How())` | `Result(int, io.Error)`, the code it ends with, or 128 and the signal that ended it. It writes where this program does, and reads there too unless `how` has an `input`. `joined` changes nothing |
| `one.capture(args, how = How())` | `Result(Captured, io.Error)` with `code`, `stdout` and `stderr` |
| `one.start(args, how = How())` | `Result(Running, io.Error)`, while it goes on; `wait!()` on that gives what `capture` does |
| `one.stream(args, how = How())` | `Result(Stream, io.Error)`, to talk with it while it runs. What it writes for people goes where this program does, unless `how` joins it |
| `sys.env.get(name)` | `Option(str)`. A function that only needs this takes a `&process.Env` |
| `sys.env.names()` | `List(str)`, of all that are set |

`How` says what a program is started with, and every part can be left out:

| Part | Is |
|---|---|
| `input = ""` | what it reads |
| `dir = "."` | where it starts |
| `joined = False` | whether what it writes for people goes to `stdout` too, in the order in which it came |
| `time: Option(int)` | how many nanoseconds it may take. After that it is ended, and `wait!` gives `io.TimedOut` |
| `memory: Option(int)` | how many bytes it may ask for |
| `without = []` | the names of variables that it does not get, others it does |
| `env = []` | variables that it gets besides, or with another value: `[("LANG", "C")]` |

A `Program` is the right to start that one. What a program starts never outlives it: a `Running` that nobody has any more is ended, and so is every one when the program itself ends.

## While it runs
| On a `Running` | Gives |
|---|---|
| `wait!()` | `Result(Captured, io.Error)`, when it has ended |
| `code!()` | `Result(Option(int), io.Error)`, the code that it ended with, or `None` while it runs. Waits for nothing |
| `signal(which)` | `Result((), io.Error)`, with `Terminate`, which asks it to end, `Kill`, which does not ask, `Hangup`, `Interrupt`, `Quit`, `User1` or `User2`. One that has ended hears nothing, and that is no error |

A `Stream` is an `io.Reader` and an `io.Writer`, with `signal` as well. `finish!()` says that nothing more will come from here, and `wait!()` says the same, lets go what the program still writes, and gives its code. There is room for some 64 KB each way: when both sides write more than that and nobody reads, both wait. `how.time` ends that with `io.TimedOut`, and `capture` never has the trouble, since what it gives to a program and gets from it are files in memory.

```parts
use std.io
use std.process

// Asks a program that answers each line with one.
answers := (one: &process.Program, questions: &List(str)) -> Result(List(str), io.Error) {
    var out: List(str) = []
    stream := one.stream(&[])?
    var lines := io.lines(&stream)
    for question in questions {
        io.write_str(&stream, "{question}\n")?
        Some(line) := lines.next!() else => break
        out.push!(line?)
    }
    Ok(out)
}
```

`process.machine` is the machine that the program was made for, as `uname -m` says it: `x86_64` or `aarch64`.
