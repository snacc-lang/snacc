# std.fs

Files and directories. You work through a `Dir`, the right to what is below one directory. Programs for reading, writing, links and watching are in [examples/fs.md](examples/fs.md).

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

A function that takes a `&fs.Reader` or a `&fs.Writer` also accepts the files of `std.testing`. `Reader` has `read`, `read_into`, `reader`, `stat`, `list`, `has`, `canonicalize`, `dir` and `child`. `Writer` has `write`, `write_atomic`, `copy`, `make_dir`, `rename`, `remove` and `remove_all`.

A function that opens files takes `(F: fs.Handle, D: fs.Opener(F))`: a `Dir` with its `File`, or a directory [for tests](../testing.md#files-that-are-opened) with its own. Through the interface all of `open(path, how, mode)` is given. `make_dirs` reads and writes, so a function that passes its own directory to it is `(D: fs.Reader + fs.Writer)`.

## Paths stay inside

- An absolute path, a `..` that leaves the directory and a link that leads out are `io.Outside`.
- The system checks this while it resolves the path, so nobody can swap a link in between.
- `sys.fs` has no such border. For C, which takes paths, [`raw`](c.md#who-may) has `dir.located()`: the path from the root.
- A `/` at the end of a path means the directory itself. So for `remove`, `rename`, `symlink` and `read_link`, a file or a link there is `io.NotDir`.

## Open and read

The functions below are on a `Dir`. Those that can fail return a `Result` with an `io.Error`.

| Function | Returns |
|---|---|
| `dir(path)` | a `Dir` for what is below |
| `child(path)` | the same for a directory itself: a link at the end of the path is `NotDir` |
| `socket(path)` | a [Unix socket](../network/sockets.md#unix-sockets) of that name, to listen or connect |
| `read(path)` | all of an ordinary file, as `List(u8)` |
| `read_into(path, &mut out)` | `()`. Appends the file to `out` |
| `reader(path, at = 0)` | an `any io.Reader` of the file, from byte `at` |
| `list(path)` | `List(Entry)`, sorted by name |
| `has(path)` | `bool` |
| `canonicalize(path)` | the path without links, `.` and `..` |
| `open(path, how = Read, mode = fs.mode(6, 4, 4))` | a `File` |
| `fs.read_str(&dir, path)` | a file as a string |

- `read` gives `io.NotFile` for a pipe or a device, which may never end. Use `open` and read it piece by piece.
- Reuse one list with `read_into` to read many files without new memory.
- `canonicalize` needs the whole path to exist. A link that leads out is `io.Outside`.
- An `Entry` has `name`, `kind` (`File`, `Dir`, `Symlink`, or `Other` for a pipe, socket or device) and `is_dir`, which is also true for a link to a directory below the `Dir`.
- `how` is `Read`, `Write`, `Append` or `New`. `New` gives `io.Exists` when anything is there, a link too.
- `mode` applies to a file that gets created: what the owner, the group and all others can do, 4 to read, 2 to write and 1 to run.

## Write and remove

| Function | Does |
|---|---|
| `write(path, bytes)` | creates the file or replaces its contents |
| `write_atomic(path, bytes)` | the same, atomically, also across a crash |
| `fs.write_str(&dir, path, text)` | writes a string as a file |
| `copy(path, to)` | copies atomically, with the permissions. It does not wait for the disk |
| `rename(path, to)` | renames, atomically replacing a file at `to` |
| `set_mode(path, mode)` | changes the mode of a file or a directory, also of one that you may not open |
| `remove(path)` | removes a file or an empty directory |
| `remove_all(path)` | removes it with everything below |
| `make_dir(path)` | creates a directory in one that exists |
| `fs.make_dirs(&dir, path)` | creates a directory and all missing parents. An existing one is fine, and so is `""`, which `paths.dir` gives for a name |

- A negative `at` for `reader` or `seek` is `io.BadPath`. A mode outside of 0 to 0o7777, or a digit of `fs.mode` outside of 0 to 7, panics. `write_atomic` and `copy` give `io.IsDir` for a path that can only be a directory, such as `d/`.
- `write_atomic` keeps the mode of an existing file, and a new one gets what `write` would give it. It replaces a symlink itself.
- `remove_all` removes a link and keeps what it points to. A path that ends in `.` or `..` is `io.BadPath`.

## Inspect

| Function | Returns |
|---|---|
| `stat(path)` | a `Stat`. It follows symlinks |
| `lstat(path)` | the same for a link itself, whose `kind` is `Symlink` |

A `Stat` has:

- `size`, `mode`, and `kind`, as that of an `Entry`
- `modified`, `accessed`, `created`, in nanoseconds since 1970. [`set_times`](#files) sets the first two. `created` is an `Option`, since not every disk keeps it, and many do not record `accessed` exactly
- `allocated`, the bytes it takes on disk, and `links`, how many names it has
- `id`, a pair of `disk` and `file` that is the same for two names of one file

## Walk a directory

`fs.walk(&dir, path, skip = ...)` returns an `fs.Walk` of everything below a directory:

- `entries`: each an `Entry` whose `name` is its path in there. A directory comes before its contents.
- `unread`: the errors of directories that could not be read.
- `files()`: the paths of everything but directories, or the first of those errors.

An entry for which `skip(&entry)` returns true is left out, with everything below it. A walk follows no link, not even one that replaces a directory while it walks. Like `remove_all`, it holds each directory open on the way down, so a very deep tree is `io.TooManyOpen`.

## Links, watching, temporary files

| Function | Does |
|---|---|
| `symlink(to, link)` | creates `link`, a symlink to `to`, as `ln -s` does |
| `read_link(path)` | returns the target of a symlink |
| `watch(paths)` | returns an `fs.Watch` for these files or directories |
| `temp_dir(path)` | returns a `Temp`: a new directory below `path`, with its `dir` and `path` |

- `watch.changed(timeout)` waits for one change, and returns `Ok(False)` when it takes longer than `timeout`. For the next change make a new `watch`, since another file can be at the path by then.
- **Linux and macOS do not look below a directory**, so take [`track`](track.md) for a tree. What counts differs. Linux tells of a file in a directory that was written, made, moved or removed. macOS does not tell of a write to a file in a watched directory, so watch that file. Windows tells of everything below a directory, also of the neighbours of a watched file, and watches at most 63 directories, more are `io.Unsupported`.
- A `Temp` directory is removed with all it contains when it is dropped.

## Files

A `File` is closed when it is dropped, and has:

| Function | Does |
|---|---|
| `read(max)` | reads up to `max` bytes |
| `read_into(&mut out, max)` | appends them to a list and returns how many came |
| `write(bytes)` | writes them |
| `seek(to)` | moves to this position from the start |
| `truncate(len)` | cuts the file or extends it with zeros |
| `sync()` | `fsync`. On Windows a file opened only to read is `io.Denied` |
| `len()`, `stat()`, `path()` | what the file is |
| `set_mode(mode)` | changes the mode. `dir.set_mode(path, mode)` does it for a directory, or a file that cannot be opened to write |
| `set_executable()` | lets anyone who can read it run it |
| `set_times(modified, accessed)` | sets those that are given, in nanoseconds since 1970. Windows keeps 100 ns |

**A file that was opened to read stays as it is**: `write`, `truncate`, `set_mode`, `set_executable` and `set_times` are `io.Denied`. So whoever gets a `&fs.File` can do no more than it was opened for.

**Windows has no modes.** A file is read-only there without the 2 for the owner, and nothing else of a mode counts. Links need developer mode or an administrator, else they are `io.Denied`. A name below a `Dir` keeps a dot or space at its end, which a path loses. A directory does not replace an empty one by `rename`.

## std.fs.lock

`use std.fs.lock` adds two methods to a `File`, each returning a `Result((), io.Error)`: `lock(shared = False, wait = True)` and `unlock()`. They use `flock` on Linux and macOS and `LockFileEx` on Windows.

- Many programs can hold a shared lock, only one an exclusive lock.
- Without `wait`, a file that is locked elsewhere is `io.Busy`.
- A second `lock` on a `File` gives up the first before it takes the new one, so **after an error the `File` holds no lock**.
- The lock goes with the file, also when the program dies. A task that waits for one cannot be stopped.
- On Linux and macOS a lock only binds those who ask for one. Windows also stops others from reading and writing.

```
use std.fs
use std.fs.lock
use std.io

main := (sys: System) -> Result {
    file := sys.fs.open("lock", fs.Write)?
    file.lock()?
    other := sys.fs.open("lock")?
    sys.stdout.print("{other.lock(wait = False) is Err(why) and why.kind == io.Busy}")
    file.unlock()?
    sys.stdout.print("{other.lock(shared = True, wait = False) is Ok(_)}")
    Ok(())
}
```
```output
True
True
```
