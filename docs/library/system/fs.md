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

A function that takes a `&fs.Reader` or a `&fs.Writer` also accepts the files of `std.testing`. `snacc doc fs` lists what a `Dir`, a `File` and the two interfaces have, with what each does. An `Adder` can [only add](less.md#files-that-only-grow-stdfs): `add`, `append` and `make_dir`. [`limited`](less.md#files-up-to-a-size-stdfs) gives a `Dir` for so many bytes.

A function that opens files takes `(F: fs.Handle, D: fs.Opener(F))`: a `Dir` with its `File`, or a directory [for tests](../testing.md#files-that-are-opened) with its own. Through the interface all of `open(path, how, mode)` is given. `make_dirs` reads and writes, so a function that passes its own directory to it is `(D: fs.Reader + fs.Writer)`.

## Paths stay inside

- An absolute path, a `..` that leaves the directory and a link that leads out are `io.Outside`.
- The system checks this while it resolves the path, so nobody can swap a link in between.
- `sys.fs` has no such border. For C, which takes paths, [`raw`](c.md#who-may) has `dir.located()`: the path from the root.
- A `/` at the end of a path means the directory itself. So for `remove`, `rename`, `symlink` and `read_link`, a file or a link there is `io.NotDir`.

## Open, write, walk

- `sys.fs.open(path, how)` gives a `File`. `how` is `Read`, `Write`, `Append` or `New`, and it is closed when it is dropped.
- `write_atomic`, `copy` and `rename` replace a file in one step, so a reader never sees half of one.
- `fs.walk` lists everything below a directory and follows no link.
- `temp_dir` gives a directory that is removed with all in it when it is dropped.

**A file that was opened to read stays as it is**: `write`, `truncate`, `set_mode`, `set_executable` and `set_times` are `io.Denied`. So whoever gets a `&fs.File` can do no more than it was opened for.

## Systems differ

- `watch` waits for a change of some files or directories. **Linux and macOS do not look below a directory**, so take [`track`](track.md) for a tree. What counts differs. Linux tells of a file in a directory that was written, made, moved or removed. macOS does not tell of a write to a file in a watched directory, so watch that file. Windows tells of everything below a directory, also of the neighbours of a watched file, and watches at most 63 directories, more are `io.Unsupported`.
- **Windows has no modes.** A file is read-only there without the 2 for the owner, and nothing else of a mode counts. Links need developer mode or an administrator, else they are `io.Denied`. A name below a `Dir` keeps a dot or space at its end, which a path loses. A directory does not replace an empty one by `rename`.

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
