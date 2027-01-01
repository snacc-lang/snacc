# Files

A program reaches files through `sys.fs`. A function that takes a `&fs.Reader` can read and nothing else, and `sys.fs.dir("data")?` is the right to what is below `data` and no more: [system](../language/system.md).

The programs here make a directory of their own, so that you can run them as they are.

## Read a file line by line
`io.lines` reads as it goes, so the file can be larger than memory. Each line is a `Result`.

```
use std.fs
use std.io
use std.strings

main := (sys: System) -> Result((), io.Error) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    dir := temp.dir()
    fs.write_str(dir, "log.txt", "ok a\nerror b\nok c\n")?

    file := dir.open("log.txt")?
    for line in io.lines(&file) {
        text := line?
        if text.starts_with("error") { sys.stdout.print(&text) }
    }
    Ok(())
}
```
```output
error b
```

For a file that fits in memory, `fs.read_str(&sys.fs, "log.txt")?.lines()` is enough.

## Write a file
`write` replaces the file. `write_atomic` does it so that a reader, or a crash, never sees half. To add at the end, open with `fs.Append`.

```
use std.fs
use std.io
use std.strings

main := (sys: System) -> Result((), io.Error) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    dir := temp.dir()
    dir.write_atomic("state", &"1\n".bytes())?
    log := dir.open("state", fs.Append)?
    log.write(&"2\n".bytes())?
    sys.stdout.print(fs.read_str(dir, "state")?.trim())
    Ok(())
}
```
```output
1
2
```

## Walk a directory
```
use std.fs
use std.io
use std.strings

main := (sys: System) -> Result((), io.Error) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    dir := temp.dir()
    fs.make_dirs(dir, "src/net")?
    fs.write_str(dir, "src/main.sn", "")?
    fs.write_str(dir, "src/net/tcp.sn", "")?
    fs.write_str(dir, "src/notes.md", "")?

    // What `skip` says yes to is left out, with all below it.
    found := fs.walk(dir, "src", skip = (entry) { entry.name.ends_with(".md") })?
    for path in found.files()? { sys.stdout.print(&path) }
    Ok(())
}
```
```output
main.sn
net/tcp.sn
```

[`sys.fs.track`](../library/system/track.md) tells what changes below a directory while your program runs.

Patterns like `**/*.sn` and the rules of `.gitignore` are in [globs](../library/system/glob.md).

## Filter stdin
`printf 'b\na\n' | snacc run sort.sn` prints `a`, then `b`.

```parts
use std.io
use std.sort

main := (sys: System) -> Result((), io.Error) {
    mut all: List(str) = []
    for line in io.lines(&sys.stdin) { all.push!(line?) }
    all.sort!()
    out := io.buffered(&sys.stdout)
    for line in all { io.write_str(&out, "{line}\n")? }
    out.flush()
}
```

`sys.stdout.print` writes a line at a time, which is right for people. For many lines, `io.buffered` is faster.
