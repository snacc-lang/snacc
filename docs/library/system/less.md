# Lend less

Each right can be made smaller in one line, before you lend it. What you get is of the same type, so the code that takes it stays as it is. Nobody can make it larger again.

For the network that is [`net.only` and `net.public`](../network/net.md#a-part-of-the-network), and for files [`dir`](fs.md).

## Variables, std.process

`sys.env.only(&names)` shows these variables alone. Any other is not set for whoever gets it, and `names()` leaves it out, so the tokens that stand in the rest are not even known to be there.

```
main := (sys: System) {
    some := sys.env.only(&["PATH", "LANG"])
    sys.stdout.print("{some.get("PATH") is Some(_)} {some.get("HOME") is None}")
    // Less of less. It does not get `HOME` back.
    less := some.only(&["HOME", "PATH"])
    sys.stdout.print("{less.names()}")
}
```
```output
True True
["PATH"]
```

On Windows `Path` and `PATH` are the same variable, as everywhere there.

**It does not hide them from the system.** A program that is started gets all variables, unless [`env`](process.md#options) takes some away, and on Linux `/proc/self/environ` has them for whoever may read files there.

## Programs, std.process

`sys.process.only(&names)?` starts these programs alone. It returns a `Result(Process, io.Error)`, which is `io.NotFound` when one of them is not there.

```
use std.io

main := (sys: System) -> Result(()) {
    tools := sys.process.only(&["true"])?
    sys.stdout.print("{tools.program("true")?.run(&[])?}")
    sys.stdout.print("{tools.program("sh") is Err(why) and why.kind == io.Outside}")
    sys.stdout.print("{tools.only(&["sh"]) is Err(_)}")
    Ok(())
}
```
```output
0
True
True
```

- Each name is looked up once, when you call `only`. A `PATH` that changes later brings in no other program, and a path like `./tool` stays the one from here, wherever `dir` starts it.
- A program is asked for by the name that it was listed by. `git` does not allow `/usr/bin/git`.
- `current`, `from_bytes` and `fork` are `io.Outside`. Take the `Program` of `current` before, and lend that.

**What is started has every right of the user.** With `sh`, `env`, `find` or even `git` in the list, whoever has it can run anything, since those start others. The same holds for whoever may write where the program stands. List what does one thing, and take the variables that it does not need away with [`env`](process.md#options).

## Files that only grow, std.fs

A function that takes a `&fs.Adder` can add to a directory, and not change what is there. That is enough for logs and backups.

| Function | Does |
|---|---|
| `add(path, &bytes)` | makes a file with these bytes, and is `io.Exists` when anything has that name |
| `append(path, &bytes)` | puts the bytes behind what the file has, and makes it when it is not there |
| `make_dir(path)`, `dir(path)`, `child(path)` | as those of a [`Dir`](fs.md) |

```
use std.fs
use std.io

keep := (to: &fs.Adder, day: str) -> Result((), io.Error) {
    to.add("{day}.backup", &"all of it".bytes())?
    to.append("log", &"kept {day}\n".bytes())
}
main := (sys: System) -> Result(()) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    keep(temp.dir(), "monday")?
    keep(temp.dir(), "tuesday")?
    // The backup of monday stays the first one.
    sys.stdout.print("{keep(temp.dir(), "monday") is Err(why) and why.kind == io.Exists}")
    sys.stdout.print(fs.read_str(temp.dir(), "log")?)
    Ok(())
}
```
```output
True
kept monday
kept tuesday

```

A `Dir` is one, and so is the directory [for tests](../testing.md). Whoever has the `Adder` cannot find out what else is behind it. It cannot read either: a function that needs both takes `(D: fs.Adder + fs.Reader)`.

**It does not hide that something was added, nor keep the disk from filling up**, and lines that somebody appended can say anything. An `add` that fails halfway leaves a part, which the next one finds. It holds for the code that you lend it to, and not for other programs.

## Files up to a size, std.fs

`dir.limited(bytes)?` is the same directory, through which at most so many bytes are written, all files together. Use it for uploads, and to unpack the archives of strangers.

```
use std.io

main := (sys: System) -> Result(()) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    small := temp.dir().limited(10)?
    small.write("a", &"1234567".bytes())?
    more := small.write("b", &"1234567".bytes())
    sys.stdout.print("{more is Err(why) and why.kind == io.Outside} {temp.dir().stat("b")?.size}")
    // What was refused took nothing, so these still fit.
    small.write("b", &"123".bytes())?
    Ok(())
}
```
```output
True 0
```

- Every `Dir` and `File` that comes from it takes from the same bytes, `temp_dir` and the copies of `copy` as well. From a `limited` one, `limited` gives one that is held to both.
- **What was written once stays counted**, also when the file is replaced or removed. A gap that `seek` or `truncate` leaves behind the end of a file counts too.
- A write that does not fit writes nothing, but `write` and `write_atomic` have made or emptied a file by then, as on a full disk.

**It counts bytes and no files.** A million empty files or directories fit into it and still fill a disk, so count those yourself. What you do with the original `Dir`, and what other programs write, is not counted.
