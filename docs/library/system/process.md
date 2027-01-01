# std.process

Run other programs, and read environment variables. `sys.process` is the right to start programs (see [system](../../language/system.md)), and `sys.env` has the environment variables.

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
| `one.stream(args, how = Options(), apart = False)` | `Result(Stream, io.Error)`, with pipes for input and output |
| `one.terminal(args, size = (80, 24), how = Options(), raw = False)` | a `Stream` to a program that sees a [terminal](#at-a-terminal) of this `(width, height)` |
| `sys.process.fork()` | `Result(Option(Child), io.Error)`, a [copy](#copies) of this program |

- `program(name)` with no `/` finds what a shell would. With a path, it is looked up when it starts, from the directory where it starts.
- `run` shares your output, and your input unless `how` has an `stdin`. `merged` changes nothing there.
- `stream` inherits your stderr, unless `how` has `merged`. With `apart = True` it gets a pipe of its own, for `read_either`.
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
| `cpu: Option(int)` | how many nanoseconds of [CPU time](process/cpu.md) it may use; below 0 panics |
| `confined = False` | whether it can open nothing by itself, only use what it was given |
| `foreground: Option(bool)` | whether it stays in your process group. Unset, `run` and `spawn` without `stdin` do |
| `env = process.Patch(set = [], remove = [], clear = False)` | changes to its environment; a name that `set` has twice gets the last value |

`env` takes `set` pairs such as `[("LANG", "C")]`, the names in `remove`, and with `clear` only those in `set`. `confined` covers files and other programs. On Windows it works for programs of snacc, and others keep the rights they are loaded with. Elsewhere it is `io.Unsupported`.

## While it runs

| On a `Child` | Returns |
|---|---|
| `wait()` | `Result(Captured, io.Error)`, once it has ended |
| `status()` | `Result(int, io.Error)`, only the exit code, once it has ended |
| `ending()` | `Result(Ending, io.Error)`, the same as `process.Exited(code)` or `process.Killed(signal)` |
| `output()` | `Result(List(u8), io.Error)`, what it wrote to stdout so far |
| `poll(timeout = 0)` | `Result(Option(int), io.Error)`, the exit code, or `None` while it still runs, now or after so many nanoseconds |
| `cpu()` | `Result(int, io.Error)`, the nanoseconds of [CPU time](process/cpu.md) it used so far, or until it ended |
| `signal(which)` | `Result((), io.Error)` |
| `pid()` | `int`, the number that the system knows it by, as for a debugger |
| `stop(grace)` | `Result(int, io.Error)`, once it and [all that it started](#ending-all-of-it) have ended |

`which` is `Terminate` (asks it to end), `Kill` (does not ask), `Hangup`, `Interrupt`, `Quit`, `User1` or `User2`. Signaling a child that has ended does nothing and is no error. On Windows `Terminate` and `Kill` both end it at once, and the others are `io.Unsupported`.

Only `ending` tells a program that exits with 139 from one that signal 11 ended, for which `status` gives 139 too. `code()` of an `Ending` is that one number. Windows has no signals, so there it is always `Exited`. A shell that runs a program for you exits with 139 itself when that one is killed.

A `Stream` is an `io.Reader` and an `io.Writer`. `signal`, `poll`, `pid`, `cpu`, `ending` and `stop` are those of a `Child`, and what the program writes while it is stopped is lost.

| On a `Stream` | Returns |
|---|---|
| `ready(timeout)` | `Result(bool, io.Error)`, whether reading would not wait, now or within so many nanoseconds |
| `write_within(bytes, timeout)` | `Result(int, io.Error)`, how many of them the program took within so many nanoseconds. `write` waits for all |
| `close_stdin()` | `Result((), io.Error)`. Its stdin has ended, and writing is `io.Closed`. At a [terminal](#at-a-terminal) it can fail |
| `read_either(most, timeout = None)` | `Result(Said, io.Error)`: `Stdout(bytes)`, `Stderr(bytes)`, `Silent` when that many nanoseconds are over, or `Over` when both have ended |
| `status()` | `Result(int, io.Error)`, the exit code. It closes its stdin and discards the rest of the output |
| `resize((width, height))` | `Result((), io.Error)`. Gives its terminal another size, as a dragged window does |

A program with its stderr `apart` waits when nobody reads one of the two pipes, so read it with `read_either` only. What was written to both at about the same time can come in either order.

With a timeout of 0, `write_within` writes what there is room for. Fewer than all are also written when an error comes behind them, which the next call gives: so go on with `bytes.slice(count, bytes.len())`.

For a program that may never end, or say more than fits into memory, `limited(most, silence)` makes a `process.Limited` of the stream: at most so many bytes, and never so many nanoseconds without one. `next()` waits 50 ms at most and gives `Bytes(all)`, `Quiet` for nothing yet, `Done`, or `TooMuch` or `TooSilent` when it was stopped. `moved()` begins the silence again, `status()` gives the exit code, and `stop(grace)` ends it.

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
        Some(line) := lines.next() else => break
        out.push(line?)
    }
    Ok(out)
}
```

## At a terminal

`terminal` starts a program that finds a terminal as its input, output and error, for one that behaves otherwise at a pipe. `how.stdin` is typed into it.

The terminal does what one does: it shows what is typed again, writes `\r\n` for `\n`, and takes some bytes as keys. Enter is `\r`. Ctrl-C (byte 3) interrupts, Ctrl-D (byte 4) at the start of a line ends the input, and byte 127 takes back the one before. It holds a line until it ends, and loses what is longer than 4095 bytes on Linux, and less on macOS.

`close_stdin` types Ctrl-D twice, which also ends the input in the middle of a line. A program that takes each key as it is, as an editor does, decides by itself what ends it. There `close_stdin` is `io.Unsupported`, and you write what that program wants.

**With `raw = True` every byte goes through as it is, both ways.** No byte ends the input, so end such a program with `stop`. One that sets up the terminal itself changes that again.

On Windows this is a pseudoconsole (ConPTY), from Windows 10 1809 on:

- It draws what the program shows anew, so the text comes with sequences that move and clear. Look for words in it, not for whole lines.
- `raw = True` is `io.Unsupported`: a console never passes bytes on as they are.
- Ctrl-Z and Enter end the input, only at the start of a line. `close_stdin` types them, and cannot tell whether the program takes them so.
- New versions first ask what the terminal can do (`\x1B[c`), and wait up to some seconds for the answer. A terminal behind [`terminal.raw`](../terminal/raw.md) gives it.

To hand your own terminal over to such a program, see [`terminal.raw`](../terminal/raw.md).

## Copies

`fork` makes a copy of this program that goes on from the same place with everything in memory. It returns `None` in the copy, and the `Child` in the original, whose `wait()` gives what the copy wrote. That suits a program that holds much and answers questions which use it up. The [example](examples/process.md) has one.

- Memory is shared until one of the two writes to it, so a copy starts in about a millisecond, however much there is. Neither sees what the other changes, and a panic in the copy ends only the copy.
- **The copy has to end with `exit`**, since both run what comes after `fork`.
- Only the thread that called `fork` goes on in the copy, which starts others of its own when it needs them. Its stdin is empty.
- Open files and connections belong to both.
- On Windows `fork` is `io.Unsupported`.

## Time and groups

A child that is not in the foreground leads its own process group (on Windows a job). Ending it, by timeout, drop or `signal`, also ends everything it started that stayed in the group. A foreground child is ended or signaled alone.

- A foreground child can read from the terminal, and Ctrl-C reaches it and what it starts.
- A child in its own group that reads from the terminal is stopped by the system. A program that asks for a password needs `foreground = Some(True)`.
- Ctrl-C ends your program and with it the child, but not what the child started. To end that too, [catch the signal](signals.md) and pass it on with `signal`.
- The same holds when your program is killed, except on Windows, where the job ends as a whole. On macOS the child itself also goes on.

Nothing watches the clock by itself. A child past its `timeout` is ended when `wait` or `poll` finds it so, or a `Stream` waits for it, and those give `io.TimedOut`. Reading and writing a `Stream` give `io.TimedOut` then too, but do not end it. A child that ended by itself, however long it took, gives its code later. A time below 0, as a `timeout` or a `grace`, is over at once.

## Ending all of it

`stop(grace)` asks a child and every process below it with `Terminate`, and after `grace` nanoseconds kills what still runs. It finds those below also when they lead groups of their own. What one of them starts because it was asked is asked too. One whose parent had ended before is not found, and neither is what a child in the foreground starts after it was asked and leaves behind.

## Environment

| Function | Returns |
|---|---|
| `sys.env.get(name)` | `Option(str)`. A function that only needs this takes a `&process.Env` |
| `sys.env.temp()` | `str`, the directory for temporary files, for [`fs.temp_dir`](fs.md) |
| `sys.env.names()` | `List(str)`, the names of all variables set |

## Platforms

- On Windows a `.bat` or `.cmd` file is `io.NotExec`, since nobody can quote arguments for it safely.
- macOS cannot limit the `memory` of another program: that is `io.Unsupported`.
- `process.arch` is the machine the program was built for, as `uname -m` says it: `x86_64` or `aarch64`. `process.system` is its system: `linux`, `windows` or `macos`.

## Example

A program that runs, captures, streams and signals others is in [examples/process.md](examples/process.md). Another [measures others](process/cpu.md).
