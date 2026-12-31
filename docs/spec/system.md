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

## std.io
| Name | Is |
|---|---|
| `Reader` | interface: `read(most: int) -> Result(List(u8), Error)`, at most so many bytes and nothing at the end |
| `Writer` | interface: `write(bytes: &List(u8)) -> Result((), Error)` |
| `Input` | `sys.stdin`, a `Reader` with `ready(within: int) -> Result(bool, Error)`: whether `read` would not wait, now or within so many nanoseconds. The end counts too. `is_piped()` says whether a pipe, a file or a socket is there, and no terminal or `/dev/null` |
| `Output` | `sys.stdout` and `sys.stderr`, a `Writer` with `print(text: str, end: str = "\n")` for people, which writes a line and panics when it cannot write and ends the program with 141, without a word, when the reader is gone, `is_tty()`, whether a person is likely to, and `dimensions()`, an `Option` of the `width` and `height` of the terminal in cells |
| `read_all(from: &Reader)`, `read_str(from)` | everything that comes, as `Result(List(u8), Error)`, or as a `str` |
| `write_str(to: &Writer, text: &str)` | `Result((), Error)` |
| `copy(from: &Reader, to: &Writer)` | `Result(int, Error)`: everything goes from one to the other, piece by piece |
| `lines(from: &Reader, max: int = int.max())` | goes through the lines, each a `Result(str, Error)`: `for line in io.lines(&sys.stdin) { sys.stdout.print("{line?}") }` in a function that gives a `Result`. It reads ahead, so whoever stops in the middle asks the same one for the rest: `next!()`, `exact!(count)` for so many bytes, `rest!()` for all of them. A line with more than `max` bytes, not counting its end, is `TooLong`, for what strangers send, and the next one is the line behind it |
| `buffered(to: &Writer)` | a buffered `Writer`, which tasks can share: what is written first leaves first. `flush()` writes the rest, and so does dropping it, which panics on an error |
| `Error` | `what`, the path or name it was about, and `kind`. Written out it says both, so nobody has to add the path |
| `Kind` | `NotFound`, `Denied`, `Exists`, `NotDir`, `IsDir`, `NotFile`, `NotEmpty`, `NotExec`, `NotLink`, `BadPath`, `Outside`, `CrossDevice`, `Busy`, `Full`, `TimedOut`, `Refused`, `Unreachable`, `UnknownHost`, `BadAddress`, `TooLong`, `TooManyOpen`, `Closed`, `Stopped`, which is what a wait in a [task](concurrency.md) gives once its loop was left, `Corrupt`, for bytes that were changed or cut on the way, as only an encrypted stream can tell, `Alert(why)`, when the other side of such a stream said why it ends it, `Unsupported`, for what the system cannot do, or `Other(number)` |

## std.fs
| On a `Dir` | Gives |
|---|---|
| `dir(path)` | `Result(Dir, io.Error)`, the right to what is below |
| `child(path)` | the same, of a directory itself: a link at the end of the path is `NotDir` |
| `read(path)` | `Result(List(u8), io.Error)`, all of an ordinary file. A pipe or a device may never end, so that is `io.NotFile`, and `open` reads it piece by piece |
| `read_into(path, &mut out)` | `Result((), io.Error)`, the same behind what `out` holds. A list that is used for file after file needs no new memory |
| `list(path)` | `Result(List(Entry), io.Error)` by name; an `Entry` has `name`, `kind`, which is `File`, `Dir`, `Link` or `Other` for a pipe, a socket or a device, and `is_dir`, which a link to a directory is too |
| `has(path)` | `bool` |
| `reader(path, at = 0)` | `Result(any io.Reader, io.Error)`, the file from the byte `at` on as something that reads, for code that takes a `&fs.Reader` |
| `canonicalize(path)` | `Result(str, io.Error)`, the path without links, `.` and `..`. All of it has to be there. A link that leads out is `io.Outside` |
| `write(path, bytes)` | `Result((), io.Error)`; makes the file or replaces what it held |
| `write_atomic(path, bytes)` | the same, atomically, also across a crash. Keeps the mode of a file that is there, and a new one has what `write` would give it. A symlink is replaced itself |
| `copy(path, to)` | atomically, with what another file holds and who can do what with that. It does not wait for the disk |
| `stat(path)` | `Result(Stat, io.Error)` with `size`, `modified`, `accessed` and `created`, in nanoseconds since 1970, `mode`, `is_dir`, `is_file`, `allocated`, the bytes that it takes on the disk, `links`, how many names it has, and `id`, a pair of `disk` and `file` that is the same for two names of one file. `created` is an `Option`, since not every disk keeps it, and many save the work of an exact `accessed`. Follows symlinks |
| `lstat(path)` | the same of a link itself, which is neither a file nor a directory |
| `symlink(to, link)`, `read_link(path)` | `Result((), io.Error)`, `Result(str, io.Error)`: makes `link`, a symlink that leads to `to`, as `ln -s` does, and returns the target of one |
| `watch(paths)` | `Result(fs.Watch, io.Error)`, whose `changed(within)` waits until one of these files or directories changes and gives `Ok(False)` when that takes longer. It is for one change. The next one needs a new `watch`, since another file can stand at the path by then |
| `temp_dir(path)` | `Result(Temp, io.Error)`, a new directory below `path` with `dir`, the right to it, and `path`. It goes with all that is in it when nobody has it any more |
| `make_dir(path)` | the same, in a directory that is there |
| `rename(path, to)` | the same, in the place of a file that stood there, all at once |
| `remove(path)` | the same, for a file or an empty directory |
| `remove_all(path)` | the same, with everything below. A link goes, and what it leads to stays. A path that ends in `.` or `..` is `io.BadPath` |
| `open(path, how = Read, mode = fs.mode(6, 4, 4))` | `Result(File, io.Error)`, with `Read`, `Write`, `Append`, or `New`, which is `io.Exists` when anything stands there, a link too. `mode` is for a file that is made: what the owner, the group and all others can do, 4 to read, 2 to write and 1 to run |

`Reader` has `read`, `read_into`, `reader`, `stat`, `list`, `has`, `canonicalize`, `dir` and `child`. `Writer` has `write`, `write_atomic`, `copy`, `make_dir`, `rename`, `remove` and `remove_all`. `fs.read_str(&dir, path)` gives a file as a string, and `fs.write_str(&dir, path, text)` makes one of it. `fs.walk(&dir, path, skip = ...)` gives an `fs.Walk` of what is below a directory: `entries`, each an `Entry` whose `name` is its path in there, a directory before what is in it, and `unread`, the errors of the directories that could not be read. What `skip(&entry)` says yes to is left out with all below it. `files()` of a `Walk` gives the paths of all but the directories, or the first of those errors. It goes through no link, also not one that takes the place of a directory while it walks. It holds each directory open on the way down, as `remove_all` does, so a very deep tree is `io.TooManyOpen`. `fs.make_dirs(&dir, path)` makes a directory and all above it that are missing, and is fine with one that is there. An absolute path, a `..` that leaves the directory and a link that leads out are `io.Outside`. The system checks that while it walks the path, so nobody can swap a link in between. `sys.fs` alone has no such border. A `/` at the end of a path names a directory itself: for `remove`, `rename`, `symlink` and `read_link` a file or a link there is `io.NotDir`.

A `File` has `read(max)`, `read_into(&mut out, max)`, which adds the bytes to a list and gives how many came, `write(bytes)`, `seek(to)` from the start, `truncate(len)` (cuts it or adds zeros), `sync()` (`fsync`), `len()`, `stat()`, `path()`, `set_mode(mode)`, and `set_executable()`, which lets anyone who can read it start it. It is closed when nobody has it any more.

`use std.fs.lock` gives a `File` the methods `lock(shared = False, wait = True)` and `unlock()`, each a `Result((), io.Error)`: `flock` on Linux and macOS, `LockFileEx` on Windows. Any number of programs can hold a shared lock, one alone an exclusive one, and without `wait` a file that is locked elsewhere is `io.Busy`. It goes with the file, also when the program dies. On Linux and macOS a lock binds only those who ask for one; Windows also keeps others from reading and writing. A task that waits for a lock cannot be stopped.

Windows has no modes: without 2 for the owner a file is read-only, and nothing else of a mode counts. A link there needs the developer mode or an administrator, or it is `io.Denied`.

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
| `listener.close()`, `listener.incoming()` | `close` ends every wait for a connection, also in other tasks, which give `Stopped` from then on. `incoming` goes through the connections until then, and leaves the listener to its owner |
| `sys.net.resolve(name, timeout = 30 * time.second)` | `Result(List(str), io.Error)`, the addresses of a host name |
| `door.accept()`, `door.port()` | `Result(Stream, io.Error)`, the next one that connects; `Result(int, io.Error)` |
| `for stream in door` | everyone who connects, for ever or until the [task](concurrency.md) is stopped, each a `Result(Stream, io.Error)`, since one that goes wrong is no reason to stop |
| `door.set_timeout(Some(nanoseconds))` | `Result((), io.Error)`; nobody who comes in time is `io.TimedOut`. `None` waits for ever |
| `sys.net.udp(port = 0, address = "127.0.0.1")`, `host.datagrams()`, `sys.net.unix(path)` | [UDP and Unix sockets](sockets.md) |

A `Stream` is a `io.Reader` and a `io.Writer`. `shutdown()` says that nothing more will come from here, and `peer_addr()` gives a `Result(Addr, io.Error)` with `host` and `port`. `set_timeout(read = Some(nanoseconds), write = Some(nanoseconds))` sets the timeouts, after which reading and writing are `io.TimedOut`. One that is left out is removed, and `timeouts()` gives both as they are. An accepted stream has none. It is closed when nobody has it any more. What goes through it is not encrypted, which [`std.crypto.tls`](tls.md) does.

```parts
use std.io
use std.net

ask := (host: &net.Host, what: str) -> Result(str) {
    stream := host.connect()?
    io.write_str(&stream, what)?
    stream.shutdown()?
    Ok(io.read_str(&stream)?)
}
```

## std.random
`Source` has `bytes(count) -> List(u8)`, good enough for keys, and `seed() -> u64`. A `Rng` gives the same numbers for the same seed, for games and tests: `mut dice := random.Rng.new(sys.random.seed())`, then:

| Function | Gives |
|---|---|
| `next!()`, `bytes!(count)` | a `u64` of any bits, and so many bytes |
| `below!(limit)`, `range!(from, to)` | an `int` up to, not including, the last |
| `float!()`, `chance!(part)` | an `f64` from 0.0 up to 1.0, and `True` in that part of all cases |
| `choose!(&list)` | `Option(T)`, a copy of one item |
| `sample!(&list, count)` | `List(T)`, copies of so many different items |
| `shuffle!(&mut list)` | nothing |

## std.testing
What stands in for the world in a test, which has no `System`:

| Function | Fits |
|---|---|
| `dir([("a/b.txt", "hello")])` | `fs.Reader` and `fs.Writer` |
| `input("text", chunk = int.max(), error = None)` | `io.Reader`, which returns at most `chunk` bytes per read, and fails at the end with the `io.Kind` in `error` |
| `output(capacity = int.max())` with `str()` | `io.Writer`, which is `io.Full` after so many bytes |
| `clock(now)`, which stands still until somebody sleeps | `time.Clock` |
| `env([("PORT", "80")])` | `process.Env` |
| `tasks(seed)`, with `tasks` and `clock` | `tasks.Tasks` and `time.Clock`: a [schedule](concurrency.md#in-a-test) |
| `entropy(seed)` | `random.Source` |
