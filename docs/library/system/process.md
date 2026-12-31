# std.process

`sys.process` is the right to start other programs, see [system](../../language/system.md), and `sys.env` has the variables around this one. A program that was started without some of its streams has nothing to read there, and what it prints is lost.

## std.process
| Function | Gives |
|---|---|
| `sys.process.program(name)` | `Result(Program, io.Error)`: the one that a shell finds under a name without `/`, or `one` at a path, which is looked up when it starts, from the directory where it starts |
| `sys.process.current()` | the same, for this program itself |
| `sys.process.from_bytes(name, image: &List(u8))` | the same, for a program without a file |
| `one.run(args: &List(str), how = Options())` | `Result(int, io.Error)`, the code it ends with, or 128 and the signal that ended it. It writes where this program does, and reads there too unless `how` has an `stdin`. `merged` changes nothing |
| `one.capture(args, how = Options())` | `Result(Captured, io.Error)` with `code`, `stdout` and `stderr` |
| `one.start(args, how = Options())` | `Result(Child, io.Error)`, while it goes on; `wait!()` on that gives what `capture` does |
| `one.stream(args, how = Options())` | `Result(Stream, io.Error)`, with pipes for its input and output. Its stderr is inherited, unless `how` has `merged` |
| `one.terminal(args, size = (80, 24), how = Options())` | a `Stream` to a program that finds a terminal of this size, `(width, height)`, as its input, output and error. `how.stdin` is typed into it, Ctrl-C (byte 3) interrupts it and Ctrl-D ends its input. `io.Unsupported` on Windows |
| `sys.process.fork()` | `Result(Option(Child), io.Error)`, a copy of this program that goes on from here with all that it has in memory. It gets `None`, and `wait!()` on the `Child` gives what it wrote. See [copies](#copies) |
| `sys.env.get(name)` | `Option(str)`. A function that only needs this takes a `&process.Env` |
| `sys.env.temp()` | `str`, the directory for files that nobody keeps, for [`fs.temp_dir`](../../language/system.md) |
| `sys.env.names()` | `List(str)`, of all that are set |

`Options` says what a program is started with, and every part can be left out:

| Part | Is |
|---|---|
| `stdin = ""` | what it reads |
| `dir = "."` | where it starts |
| `merged = False` | whether what it writes for people goes to `stdout` too, in the order in which it came |
| `timeout: Option(int)` | how many nanoseconds it may take, counted from the start. See [time and groups](#time-and-groups) |
| `memory: Option(int)` | how many bytes it may ask for |
| `confined = False` | whether it can open nothing by itself: no file, no other program, only what it was given. Windows can do this to programs of snacc, others keep the rights that they are loaded with. Elsewhere it is `io.Unsupported` |
| `foreground: Option(bool)` | whether it stays in the process group of this program. Left out, only `run` without `stdin` does |
| `env = process.Patch(set = [], remove = [], clear = False)` | variables that it gets besides or with another value, `[("LANG", "C")]`, the names of those that it does not get, and with `clear` none but those of `set` |

A `Program` is the right to start that one. A `Child` or `Stream` that nobody has any more while it runs is ended, and so is every child when the program itself ends.

## Time and groups
A child that is not in the foreground leads a process group of its own, on Windows a job. To end it, by its time, by dropping it or with `signal`, reaches all that it has started and that has stayed in the group. One in the foreground is ended or signaled alone. It can read at the terminal, and Ctrl-C reaches it and what it starts. One in a group of its own that reads there is stopped by the system, so a program that asks for a password needs `foreground = Some(True)`.

Ctrl-C does not reach a group of its own. It ends this program, and with it the child, but what the child started goes on. A program that has to end that too catches the signal and passes it on with `signal`. The same holds for a program that is killed, except on Windows, where the job ends as a whole.

Nothing watches the clock by itself. A child that runs past its `timeout` is ended when `wait!` or `poll!` finds it so, or a `Stream` waits for it: those give `io.TimedOut`. Reading and writing a `Stream` give `io.TimedOut` then too, and do not end it. One that ended by itself, however long it took, gives its code to whoever asks later.

## While it runs
| On a `Child` | Gives |
|---|---|
| `wait!()` | `Result(Captured, io.Error)`, when it has ended |
| `status!()` | `Result(int, io.Error)`, only the exit code, when it has ended |
| `output()` | `Result(List(u8), io.Error)`, what it wrote to its stdout so far, as bytes |
| `poll!()` | `Result(Option(int), io.Error)`, the exit code, or `None` while it runs |
| `signal(which)` | `Result((), io.Error)`, with `Terminate`, which asks it to end, `Kill`, which does not ask, `Hangup`, `Interrupt`, `Quit`, `User1` or `User2`. One that has ended hears nothing, and that is no error. On Windows `Terminate` and `Kill` both end it at once, and the others are `io.Unsupported` |

A `Stream` is an `io.Reader` and an `io.Writer`, with `signal` as well. `ready(within)` says whether reading would not wait, now or within so many nanoseconds. `close_stdin!()` closes its stdin. `wait!()` does that too, discards the rest of the output and returns the exit code. A pipe holds 64 KB: writing more than that without reading can deadlock, until `how.timeout` makes it `io.TimedOut`. `capture` cannot, since it uses files in memory.

```parts
use std.io
use std.process

// Asks a program that answers each line with one.
answers := (one: &process.Program, questions: &List(str)) -> Result(List(str), io.Error) {
    mut out: List(str) = []
    stream := one.stream(&[])?
    mut lines := io.lines(&stream)
    for question in questions {
        io.write_str(&stream, "{question}\n")?
        Some(line) := lines.next!() else => break
        out.push!(line?)
    }
    Ok(out)
}
```

## Copies
A copy made by `fork` shares the memory of this program until one of them writes there, so it starts in a millisecond however much that is. What it changes is seen by nobody else, and a panic ends only the copy. That suits a program that holds much and answers questions which use it up.

Only the thread that called goes on in the copy, whose stdin is empty. It has to end with `exit`, since what comes after `fork` is there twice. Files and connections that are open belong to both. Windows has nothing like it: there it is `io.Unsupported`.

```parts
use std.io
use std.process

// What is left of a list when the copy has used it up.
used := (sys: &System, given: List(int)) -> Result(int, io.Error) {
    mut all := given
    Some(copy) := sys.process.fork()? else => {
        while all.pop!() is Some(one) { sys.stdout.print("{one}") }
        exit(0)
    }
    mut running := copy
    _ = running.wait!()?
    Ok(all.len())
}
```

## Signals to this program
`sys.signals` is the right to wait for a signal that would end the program otherwise, such as Ctrl-C.

| Function | Gives |
|---|---|
| `sys.signals.catch(&[process.Interrupt, process.Terminate])` | `Result(Caught, io.Error)`. From then on these do not end the program |
| `caught.wait(timeout = None)` | `Result(process.Signal, io.Error)`, the next one in the order in which they came, `io.TimedOut`, or `io.Stopped` in a [task](../concurrency/tasks.md) that is stopped. `Some(0)` asks whether one is there |

```parts
use std.net
use std.process
use std.tasks

Part := Serves | Ends
// Answers until it is asked to end, and then finishes what it began.
serve := (all: &tasks.Tasks, door: &net.Listener, caught: &process.Caught, answer: (net.Stream) -> ()) {
    for _ in all.over(&[Serves, Ends], 2, (part) {
        part is {
            Serves => { while door.accept() is Ok(stream) { answer(stream) } }
            Ends => { _ = caught.wait() }
        }
    }) { break }
}
```

- When nobody has the `Caught` any more, its signals do again what they did before. One that came and was not asked for is gone.
- Each signal goes to one place: a second `catch` of it is `io.Busy`. `Kill` cannot be caught and is `io.Unsupported`.
- Programs that are started do not inherit it. A terminal sends Ctrl-C to those in the [foreground](#time-and-groups) too.
- On Windows `Interrupt` is Ctrl-C and Ctrl-Break, and `Terminate` is a window that is closed, a user who logs off, or the machine shutting down. After `Terminate` Windows ends the program itself within some seconds. The others are `io.Unsupported`.

On Windows a `.bat` or `.cmd` file is `io.NotExec`, since nobody can quote arguments for it safely.

macOS has no limit of `memory` for another program, so asking for one is `io.Unsupported` there. A child also goes on there when the program that started it is killed. On the other systems it ends too.

`process.arch` is the machine that the program was made for, as `uname -m` says it: `x86_64` or `aarch64`. `process.system` is the system that it was made for: `linux`, `windows` or `macos`.
