# Track a directory

`dir.track(path, skip = ...)` returns an `fs.Track`, which tells what happens below a directory, also in those made later, and the same on every system:

```sn
main := (sys: System) -> Result {
    mut track := sys.fs.track("src", skip = (one) { one.name == ".git" })?
    while {
        for change in track.next!()? { sys.stdout.print("{change.how} {change.path}") }
    }
}
```

- `next!(timeout)` waits for changes and returns them sorted by path. After `timeout` it returns an empty list. A `Change` has a `path` in the directory, and `how`, which is `Made`, `Changed` or `Gone`. A new name is `Gone` and `Made`.
- It compares the kind, size, time and `id` of each file with the last look, so a change that was taken back in between is not told. After the first sign of one it waits for `settle`, 10 ms unless you say so, to tell together what belongs together.
- A directory below it that cannot be read is an error, and so is the directory itself when it is gone. The next call looks again. Use `skip`, as for a walk, for what you don't want.
- Each call that finds something looks at all files again. On macOS each file is also held open, so a large tree can be `io.TooManyOpen`.

To hear only that one of a few files changed, [`watch`](fs.md#links-watching-temporary-files) is enough.

## Example

```sn
use std.fs
use std.time

main := (sys: System) -> Result {
    temp := sys.fs.temp_dir(".")?
    dir := temp.dir()
    fs.write_str(dir, "old", "1")?
    mut track := dir.track(".")?
    dir.make_dir("new")?
    fs.write_str(dir, "new/file", "2")?
    dir.remove("old")?
    mut names := 0
    while names < 3 {
        for change in track.next!(Some(10 * time.second))? {
            names += 1
            sys.stdout.print("{change.how} {change.path}")
        }
    }
    Ok(())
}
```
