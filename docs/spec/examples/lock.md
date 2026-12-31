# std.fs.lock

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
