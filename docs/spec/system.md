# System

A function can touch what it is given, and nothing else. What it asks for in its parameters is therefore all that it can do:

```parts
use std.fs
use std.io
use std.time

// Reads files, and cannot write any.
titles := (dir: &fs.Reader) -> Result(List(str)) {
    var out: List(str) = []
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
    sys.stdout.print("{titles(&notes)?.len()} notes at {stamp(&sys.clock)}\n")
    Ok(())
}
```

- **A right only gets smaller.** `sys.fs.dir("notes")?` reaches what is below `notes`. There is no way from it to what is above.
- **An interface hides the rest.** Whoever gets a `&fs.Reader` can read, whatever stands behind it, and cannot reach more of it. All that shows is the name of its type, in a string like `"{reader}"`.
- **What is lent comes back.** A `&dir` is gone when the call returns, since no reference outlives what it was lent to. Nothing here can be copied. Handing over `dir` itself gives it away for good.
- **Nobody makes one.** The fields are private, and `raw`, which reaches the machine, is there in `core` and in the files of `std` that start with `_` only.

What this does not promise: a program that is started has every right of the user, and so nearly has `sys.fs`, since the settings of a shell are files too. A function can also run forever or panic.

## std.io
| Name | Is |
|---|---|
| `Reader` | interface: `read(most: int) -> Result(List(u8), Error)`, nothing at the end |
| `Writer` | interface: `write(bytes: &List(u8)) -> Result((), Error)` |
| `Input` | `sys.stdin`, a `Reader` |
| `Output` | `sys.stdout` and `sys.stderr`, a `Writer` with `print(text: str)` for people, which panics when it cannot write and ends the program with 141, without a word, when the reader is gone, and `is_tty()`, whether a person is likely to |
| `read_all(from: &Reader)`, `read_str(from)` | everything that comes, as `Result(List(u8), Error)`, or as a `str` |
| `write_str(to: &Writer, text: &str)` | `Result((), Error)` |
| `copy(from: &Reader, to: &Writer)` | `Result(int, Error)`: everything goes from one to the other, piece by piece |
| `lines(from: &Reader, most: int = int.most())` | goes through the lines, each a `Result(str, Error)`: `for line in io.lines(&sys.stdin) { sys.stdout.print("{line?}\n") }` in a function that gives a `Result`. It reads ahead, so whoever stops in the middle asks the same one for the rest: `next!()`, `exact!(count)` for so many bytes, `rest!()` for all of them. A line with more than `most` bytes is `TooLong`, for what strangers send |
| `Error` | `what`, the path or name it was about, and `kind`. Written out it says both, so nobody has to add the path |
| `Kind` | `NotFound`, `Denied`, `Exists`, `NotDir`, `IsDir`, `NotFile`, `NotEmpty`, `NotProgram`, `BadPath`, `Outside`, `OtherDisk`, `Busy`, `Full`, `TimedOut`, `Refused`, `Unreachable`, `UnknownHost`, `BadAddress`, `TooLong`, `Closed`, or `Other(number)` |

## std.fs
| On a `Dir` | Gives |
|---|---|
| `dir(path)` | `Result(Dir, io.Error)`, the right to what is below |
| `read(path)` | `Result(List(u8), io.Error)`, all of an ordinary file. A pipe or a device may never end, so that is `io.NotFile`, and `open` reads it piece by piece |
| `list(path)` | `Result(List(Entry), io.Error)` by name; an `Entry` has `name`, `is_dir` and `is_link`. A link to a directory is both |
| `has(path)` | `bool` |
| `write(path, bytes)` | `Result((), io.Error)`; makes the file or replaces what it held |
| `make_dir(path)` | the same, in a directory that is there |
| `move(path, to)` | the same, in the place of a file that stood there, all at once |
| `remove(path)` | the same, for a file or an empty directory |
| `remove_all(path)` | the same, with everything below. A link goes, and what it leads to stays |
| `open(path, how = Read)` | `Result(File, io.Error)`, with `Read`, `Write`, `Append`, or `New`, which is `io.Exists` when anything stands there, a link too |

`Reader` has `read`, `list`, `has` and `dir`. `Writer` has `write`, `make_dir`, `move` and `remove`. `fs.read_str(&dir, path)` gives a file as a string, and `fs.write_str(&dir, path, text)` makes one of it. `fs.walk(&dir, path)` lists every file below a directory, by its path in it, and goes through no link. `fs.make_dirs(&dir, path)` makes a directory and all above it that are missing, and is fine with one that is there. An absolute path, a `..` that leaves the directory and a link that leads out are `io.Outside`. The system checks that while it walks the path, so nobody can swap a link in between. `sys.fs` alone has no such border.

A `File` has `read(most)`, `write(bytes)`, `len()`, `path()`, and `allow_running()`, after which it can be started. It is closed when nobody has it any more.

```parts
use std.fs
use std.io

settings := (dir: &fs.Reader) -> Result(str, io.Error) {
    dir.read("settings") is {
        Ok(bytes) => Ok(str.from(&bytes))
        Err(error) and error.kind == io.NotFound => Ok("")
        Err(error) => Err(error)
    }
}
```

## std.net
| Function | Gives |
|---|---|
| `sys.net.host(name, port)` | `Host`, the right to connect to this port of this machine and to nothing else |
| `host.connect(timeout = 30 * time.second)` | `Result(Stream, io.Error)`; asks for the address of the name and tries each one, old and new. All of that takes `timeout` at most, and so may the other side say nothing later |
| `sys.net.listen(port, address = "127.0.0.1")` | `Result(Listener, io.Error)`; port 0 is any that is free. Others only reach it at an address that they know, and `"0.0.0.0"` is all of them |
| `door.accept()`, `door.port()` | `Result(Stream, io.Error)`, the next one that connects; `Result(int, io.Error)`. After `door.set_timeout(nanoseconds)` nobody who comes in time is `io.TimedOut` |

A `Stream` is a `io.Reader` and a `io.Writer`. `finish()` says that nothing more will come from here, and `set_timeout(nanoseconds)` how long the other side may say nothing before that is `io.TimedOut`. It is closed when nobody has it any more. What goes through it is not encrypted.

```parts
use std.io
use std.net

ask := (host: &net.Host, what: str) -> Result(str) {
    stream := host.connect()?
    io.write_str(&stream, what)?
    stream.finish()?
    Ok(io.read_str(&stream)?)
}
```

## std.process
| Function | Gives |
|---|---|
| `sys.process.program(name)` | `Result(Program, io.Error)`: the one that a shell finds under a name without `/`, or `one` at a path, which is looked up when it starts, from the directory where it starts |
| `sys.process.from_bytes(name, image: &List(u8))` | the same, for a program without a file |
| `one.run(args: &List(str), how = How())` | `Result(int, io.Error)`, the code it ends with, or 128 and the signal that ended it. It writes where this program does, and reads there too unless `how` has an `input`. `joined` changes nothing |
| `one.capture(args, how = How())` | `Result(Captured, io.Error)` with `code`, `stdout` and `stderr` |
| `one.start(args, how = How())` | `Result(Running, io.Error)`, while it goes on; `wait!()` on that gives what `capture` does |
| `sys.env.get(name)` | `Option(str)`. A function that only needs this takes a `&process.Env` |

`How` says what a program is started with, and every part can be left out:

| Part | Is |
|---|---|
| `input = ""` | what it reads |
| `dir = "."` | where it starts |
| `joined = False` | whether what it writes for people goes to `stdout` too, in the order in which it came |
| `time: Option(int)` | how many nanoseconds it may take. After that it is ended, and `wait!` gives `io.TimedOut` |
| `memory: Option(int)` | how many bytes it may ask for |
| `without = []` | the names of variables that it does not get, others it does |

A `Program` is the right to start that one. What a program starts never outlives it: a `Running` that nobody has any more is ended, and so is every one when the program itself ends.

`process.machine` is the machine that the program was made for, as `uname -m` says it: `x86_64` or `aarch64`.

## std.time
`Clock` has `now()` since the start of 1970, `steady()`, which never goes back, and `sleep(nanoseconds)`. Time is an `int` of nanoseconds: `2 * time.second`, and `microsecond`, `millisecond`, `minute`, `hour`, `day`.

| Function | Gives |
|---|---|
| `time.print(nanoseconds)` | `str` for people: `1h30m`, `2.5s`, `40ms` |
| `time.parse(text)` | `Option(int)`, what `print` gives or any row of numbers with a unit each. A part of a nanosecond is `None` |
| `time.Stopwatch.new(&clock)` | one with `elapsed()`, and `lap!()`, which gives the same and starts again |
| `time.Deadline.new(&clock, after)` | one with `left()`, which is 0 at the end, and `has_passed()`. `int.most()` never comes |

## std.date
A `Date` has `year`, `month`, `day`, `hour`, `minute`, `second` and `nanosecond`, in UTC, and the ones behind the day can be left out: `date.Date(2026, 12, 29)`. The earlier one is less.

| Function | Gives |
|---|---|
| `date.of(moment)` | the `Date` of what a clock gives: `date.of(sys.clock.now())` |
| `day.moment()` | the nanoseconds since the start of 1970. What is out of range goes on in what follows, so `Date(2026, 1, 32)` is the first of February. It panics more than 292 years from there |
| `"{day}"` | as RFC 3339 has it: `2026-12-29T14:06:00Z` |
| `date.parse(text)` | `Option(Date)`, of that or of a day alone. A distance like `+01:00` is taken off |
| `day.weekday()` | `date.Monday` to `date.Sunday` |
| `date.is_leap(year)`, `date.days_in(year, month)` | `bool`, `int` |

## std.random
`Source` has `bytes(count) -> List(u8)`, good enough for keys, and `seed() -> u64`. A `Generator` gives the same numbers for the same seed, for games and tests: `var dice := random.Generator.new(sys.random.seed())`, then:

| Function | Gives |
|---|---|
| `next!()`, `bytes!(count)` | a `u64` of any bits, and so many bytes |
| `below!(limit)`, `between!(from, to)` | an `int` up to, not including, the last |
| `float!()`, `chance!(part)` | an `f64` from 0.0 up to 1.0, and `True` in that part of all cases |
| `choose!(&list)` | `Option(T)`, a copy of one item |
| `sample!(&list, count)` | `List(T)`, copies of so many different items |
| `shuffle!(&var list)` | nothing |

## std.testing
What stands in for the world in a test, which has no `System`:

| Function | Fits |
|---|---|
| `dir([("a/b.txt", "hello")])` | `fs.Reader` and `fs.Writer` |
| `input("text")`, `output()` with `str()` | `io.Reader`, `io.Writer` |
| `clock(now)`, which stands still until somebody sleeps | `time.Clock` |
| `env([("PORT", "80")])` | `process.Env` |
| `entropy(seed)` | `random.Source` |
