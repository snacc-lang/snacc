# std.process

Run other programs, read environment variables and handle signals. `sys.process` is the right to start programs (see [system](../../language/system.md)), and `sys.env` has the environment variables.

## std.process

| Function | Returns |
|---|---|
| `sys.process.program(name)` | `Result(Program, io.Error)` |
| `sys.process.current()` | the same, for this program itself |
| `sys.process.from_bytes(name, image: &List(u8))` | the same, for a program without a file |
| `one.run(args: &List(str), how = Options())` | `Result(int, io.Error)`, the exit code, or 128 plus the signal that ended it |
| `one.spawn(args, how = Options())` | `Result(Child, io.Error)`, which shares your input and output |
| `one.capture(args, how = Options())` | `Result(Captured, io.Error)` with `code: int`, `stdout: str` and `stderr: str` |
| `one.start(args, how = Options())` | `Result(Child, io.Error)`, which runs beside yours |
| `one.stream(args, how = Options())` | `Result(Stream, io.Error)`, with pipes for input and output |
| `one.terminal(args, size = (80, 24), how = Options())` | a `Stream` to a program that sees a terminal of this `(width, height)` |
| `sys.process.fork()` | `Result(Option(Child), io.Error)`, a [copy](#copies) of this program |

- `program(name)` with no `/` finds what a shell would. With a path, it is looked up when it starts, from the directory where it starts.
- `run` shares your output, and your input unless `how` has an `stdin`. `merged` changes nothing there.
- `stream` inherits your stderr, unless `how` has `merged`.
- `terminal` uses it as input, output and error. `how.stdin` is typed into it, Ctrl-C (byte 3) interrupts and Ctrl-D ends its input. It is `io.Unsupported` on Windows.
- A program that was started without some of its streams has nothing to read there, and what it prints is lost.

A `Program` is the right to start that one, with any arguments, directory and variables, which for many programs means anything. A `Child` or `Stream` that is dropped while it runs is ended, and so is every child when your program ends.

## Options

`Options` says how a program is started. Every part is optional.

| Part | Is |
|---|---|
| `stdin = ""` | what it reads |
| `dir = "."` | where it starts |
| `merged = False` | whether its stderr goes to `stdout` too, in the order it came |
| `timeout: Option(int)` | how many nanoseconds it may take from the start: [time and groups](#time-and-groups) |
| `memory: Option(int)` | how many bytes it may ask for; below 0 panics |
| `confined = False` | whether it can open nothing by itself, only use what it was given |
| `foreground: Option(bool)` | whether it stays in your process group. Unset, only `run` without `stdin` does |
| `env = process.Patch(set = [], remove = [], clear = False)` | changes to its environment; a name that `set` has twice gets the last value |

`env` takes `set` pairs such as `[("LANG", "C")]`, the names in `remove`, and with `clear` only those in `set`. `confined` covers files and other programs. On Windows it works for programs of snacc, and others keep the rights they are loaded with. Elsewhere it is `io.Unsupported`.

## While it runs

| On a `Child` | Returns |
|---|---|
| `wait!()` | `Result(Captured, io.Error)`, once it has ended |
| `status!()` | `Result(int, io.Error)`, only the exit code, once it has ended |
| `output()` | `Result(List(u8), io.Error)`, what it wrote to stdout so far |
| `poll!()` | `Result(Option(int), io.Error)`, the exit code, or `None` while it runs |
| `signal(which)` | `Result((), io.Error)` |
| `stop!(grace)` | `Result(int, io.Error)`, once it and [all that it started](#ending-all-of-it) have ended |

`which` is `Terminate` (asks it to end), `Kill` (does not ask), `Hangup`, `Interrupt`, `Quit`, `User1` or `User2`. Signaling a child that has ended does nothing and is no error. On Windows `Terminate` and `Kill` both end it at once, and the others are `io.Unsupported`.

A `Stream` is an `io.Reader` and an `io.Writer`, and also has `signal`. `resize((width, height))` gives the terminal of one from `terminal` another size, as a dragged window does. `ready(timeout)` says whether reading would not wait, now or within so many nanoseconds. `close_stdin!()` closes its stdin. `status!()` does that too, discards the rest of the output and returns the exit code.

`stop!(grace)` is that of a `Child`, and what the program still writes meanwhile is lost.

For a program that may never end, or say more than fits into memory, `limited(most, silence)` makes a `process.Limited` of the stream: at most so many bytes, and never so many nanoseconds without one. `next!()` waits 50 ms at most and gives `Bytes(all)`, `Quiet` for nothing yet, `Done`, or `TooMuch` or `TooSilent` when it was stopped. `moved!()` begins the silence again, `status!()` gives the exit code, and `stop!(grace)` ends it.

**A pipe holds 64 KB, so writing more than that without reading can deadlock**, until `how.timeout` makes it `io.TimedOut`. `capture` cannot deadlock, since it uses files in memory.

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

`fork` makes a copy of this program that goes on from the same place with everything in memory. It returns `None` in the copy, and the `Child` in the original, whose `wait!()` gives what the copy wrote. That suits a program that holds much and answers questions which use it up. The [example](examples/process.md) has one.

- Memory is shared until one of the two writes to it, so a copy starts in about a millisecond, however much there is. Neither sees what the other changes, and a panic in the copy ends only the copy.
- **The copy has to end with `exit`**, since both run what comes after `fork`.
- Only the thread that called `fork` goes on in the copy, which starts others of its own when it needs them. Its stdin is empty.
- Open files and connections belong to both.
- On Windows `fork` is `io.Unsupported`.

## Time and groups

A child that is not in the foreground leads its own process group (on Windows a job). Ending it, by timeout, drop or `signal`, also ends everything it started that stayed in the group. A foreground child is ended or signaled alone.

- A foreground child can read from the terminal, and Ctrl-C reaches it and what it starts.
- A child in its own group that reads from the terminal is stopped by the system. A program that asks for a password needs `foreground = Some(True)`.
- Ctrl-C ends your program and with it the child, but not what the child started. To end that too, catch the signal and pass it on with `signal`.
- The same holds when your program is killed, except on Windows, where the job ends as a whole. On macOS the child itself also goes on.

Nothing watches the clock by itself. A child past its `timeout` is ended when `wait!` or `poll!` finds it so, or a `Stream` waits for it, and those give `io.TimedOut`. Reading and writing a `Stream` give `io.TimedOut` then too, but do not end it. A child that ended by itself, however long it took, gives its code later. A time below 0, as a `timeout` or a `grace`, is over at once.

## Ending all of it

`stop!(grace)` asks a child and every process below it with `Terminate`, and after `grace` nanoseconds kills what still runs. It finds those below also when they lead groups of their own. What one of them starts because it was asked is asked too. One whose parent had ended before is not found, and neither is what a child in the foreground starts after it was asked and leaves behind.

## Environment

| Function | Returns |
|---|---|
| `sys.env.get(name)` | `Option(str)`. A function that only needs this takes a `&process.Env` |
| `sys.env.temp()` | `str`, the directory for temporary files, for [`fs.temp_dir`](fs.md) |
| `sys.env.names()` | `List(str)`, the names of all variables set |

## Signals to this program

`sys.signals` is the right to wait for a signal that would otherwise end your program, such as Ctrl-C.

| Function | Returns |
|---|---|
| `sys.signals.catch(&[process.Interrupt, process.Terminate])` | `Result(Caught, io.Error)`. From then on these do not end the program |
| `caught.wait(timeout = None)` | `Result(process.Signal, io.Error)`, the next one in the order they came |

`wait` returns `io.TimedOut` after the timeout, or `io.Stopped` in a [task](../concurrency/tasks.md) that is stopped. `Some(0)` asks whether one is there.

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

- When the `Caught` is dropped, its signals act as before. A signal that came but was not asked for is lost.
- Each signal goes to one place: a second `catch` of it is `io.Busy`.
- `Kill` cannot be caught and is `io.Unsupported`.
- Programs you start do not inherit it. A terminal sends Ctrl-C to [foreground](#time-and-groups) children too.
- On Windows `Interrupt` is Ctrl-C and Ctrl-Break. `Terminate` is a closed window, a logoff or a shutdown, and Windows ends the program itself some seconds after it. The others are `io.Unsupported`.

## Platforms

- On Windows a `.bat` or `.cmd` file is `io.NotExec`, since nobody can quote arguments for it safely.
- macOS cannot limit the `memory` of another program, so asking for it is `io.Unsupported`.
- `process.arch` is the machine the program was built for, as `uname -m` says it: `x86_64` or `aarch64`.
- `process.system` is the system it was built for: `linux`, `windows` or `macos`.

## Example

A program that runs, captures, streams and signals others is in [examples/process.md](examples/process.md).
