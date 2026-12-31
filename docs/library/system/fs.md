# std.fs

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

## std.fs.lock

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
