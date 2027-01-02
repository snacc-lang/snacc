# std.process

Run other programs, and read environment variables. `sys.process` is the right to start programs (see [system](../../language/system.md)), and [`only`](less.md#programs-stdprocess) the right to start some of them, and `sys.env` has the environment variables.

## std.process

- `sys.process.program(name)` finds a `Program`, as a shell would a name with no `/`.
- `run`, `spawn`, `capture`, `start` and `stream` start it: waiting or beside yours, with its output shared, kept or piped.
- `terminal` gives it a [terminal](#at-a-terminal), and `sys.process.fork()` a [copy](#copies) of this program.
- A program that was started without some of its streams has nothing to read there, and what it prints is lost.

`snacc doc process` lists all of it, with what each does.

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
| `foreground: Option(bool)` | whether it stays in your process group. Unset, `run` and `spawn` without `stdin` do |
| `env = process.Patch(set = [], remove = [], clear = False)` | changes to its environment; a name that `set` has twice gets the last value |

`env` takes `set` pairs such as `[("LANG", "C")]`, the names in `remove`, and with `clear` only those in `set`.

## While it runs

A `Child` has `wait` and `status` for when it has ended, `poll` for while it runs, and `signal` and `stop` to end it.

Only `ending` tells a program that exits with 139 from one that signal 11 ended, for which `status` gives 139 too. `code()` of an `Ending` is that one number. Windows has no signals, so there it is always `Exited`. A shell that runs a program for you exits with 139 itself when that one is killed.

A `Stream` is an `io.Reader` and an `io.Writer`, and can be signaled and stopped as a `Child`. What the program writes while it is stopped is lost.

A program with its stderr `apart` waits when nobody reads one of the two pipes, so read it with `read_either` only. What was written to both at about the same time can come in either order.

For a program that may never end, or say more than fits into memory, `limited(most, silence)` makes a `process.Limited` of the stream.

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
- Only the thread that called `fork` goes on in the copy, which starts others of its own when it needs them. Its stdin is empty. A [shared value](../concurrency/tasks.md#tasksshared) that another task was changing at that moment can be half changed, so using it in the copy panics.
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

`stop(grace)` asks a child and every process below it with `Terminate`, and after `grace` nanoseconds kills what still runs. In a [task](../concurrency/tasks.md#stopping) that is stopped it kills at once. It finds those below also when they lead groups of their own. What one of them starts because it was asked is asked too. One whose parent had ended before is not found, and neither is what a child in the foreground starts after it was asked and leaves behind.

## Environment

`sys.env` reads variables: `get(name)`, `names()`, and `temp()`, the directory for temporary files, for [`fs.temp_dir`](fs.md). [`only`](less.md#variables-stdprocess) shows some of them.

## Platforms

- On Windows a `.bat` or `.cmd` file is `io.NotExec`, since nobody can quote arguments for it safely.
- macOS cannot limit the `memory` of another program: that is `io.Unsupported`.
- `process.arch` is the machine the program was built for, as `uname -m` says it: `x86_64` or `aarch64`. `process.system` is its system: `linux`, `windows` or `macos`.

## Example

A program that runs, captures, streams and signals others is in [examples/process.md](examples/process.md). Another [measures others](process/cpu.md).
