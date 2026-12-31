# Isolation

In most languages every function can open a file or a connection, also the one deep inside a package that you added for something else. In snacc a function can only touch what somebody handed to it.

```parts
use std.fs

titles := (dir: &fs.Reader) -> Result(List(str)) {
    mut out: List(str) = []
    for one in dir.list(".")? { out.push!(fs.read_str(dir, one.name)?) }
    Ok(out)
}
main := (sys: System) -> Result {
    notes := sys.fs.dir("notes")?
    sys.stdout.print("{titles(&notes)?}")
    Ok(())
}
```

`main` gets the one `System` and nobody can make another. `titles` reads below `notes`. It can't write there, it can't read anything next to it, and it has no network. You know that from its first line.

## One rule, and what follows from it
**Access to the outside is a value.** The rules for memory do the rest: what is lent with `&` is gone when the call returns, and a directory cannot be copied, so nobody keeps one.

- A package has no permissions to list. Its signatures say what it can touch.
- A test hands in something else: `testing.dir([..])` is a directory in memory, and `testing.clock(0)` a clock that stands still.
- A function without a clock and without a random source gives the same result for the same arguments.
- Code that runs while compiling gets no `System`, so building or installing a package does nothing to your machine.
- There are no global variables that change, since those would be a way around all of it.

A right gets smaller and never larger: from `sys.fs` to one directory, and from there to `fs.Reader`, which has no `write`.

## What it costs
A function that needs the clock has to get it, and so does everything that calls it. That is more to type than a global. Scala and Odin have parameters that are passed along without being written, and they would hide the one thing we want to show.

## What it does not promise
- A program that you start has all rights of the user. `sys.process` is as good as everything.
- `sys.fs` as a whole is nearly that too, since the settings of a shell are files.
- Any function can loop forever, take all memory, or panic.
- `raw` reaches the machine, and no signature shows it. So a program has to allow it by name for each package that wants it, and [C](../library/system/c.md) needs it too.

## Threads
The same idea splits threads in two.

Using all cores gives the same result as using one, so [`std.parallel`](../library/concurrency/parallel.md) is a plain function. What it runs may not hold a file or a connection, because then the order would show.

Waiting for the world does not give the same result each time. So [`sys.tasks`](../library/concurrency/tasks.md) comes from `System`, like the clock. There is no `async`: a function that waits looks like any other, and you don't need two versions of a library.
