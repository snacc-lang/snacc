# Isolation

In most languages every function can open a file or a connection, also the one deep inside a package that you added for something else. In snacc a function can only touch what somebody handed to it.

```parts
use std.fs

titles := (dir: &fs.Reader) -> Result(List(str)) {
    mut out: List(str) = []
    for one in dir.list(".")? { out.push(fs.read_str(dir, one.name)?) }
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
**Access to the outside is a value.** The rules for memory do the rest: what is lent with `&` is gone when the call returns, and a directory cannot be copied.

- A package has no permissions to list. Its signatures say what it can touch.
- A test hands in something else: `testing.dir([..])` is a directory in memory, and `testing.clock(0)` a clock that stands still.
- A function that is given no right gives the same result for the same arguments, apart from the [two facts below](#what-it-does-not-promise).
- Code that runs while compiling gets no `System`, so building or installing a package does nothing to your machine.
- There are no global variables that change, since those would be a way around all of it.

A right gets smaller and never larger: from `sys.fs` to one directory, and from there to `fs.Reader`, which has no `write`.

## What it costs
A function that needs the clock has to get it, and so does everything that calls it. That is more to type than a global. Scala and Odin have parameters that are passed along without being written, and they would hide the one thing we want to show.

## What it does not promise
A right says what a function can reach, not what it does there, and not that it behaves.

- A program that you start has all rights of the user, so `sys.process` is as good as everything. One `Program` is too: it takes any arguments, directory and variables.
- `sys.fs` as a whole is nearly that, since the settings of a shell are files.
- `raw` reaches the machine, and no signature shows it. So a program has to allow it by name for each package that wants it, and [C](../library/system/c.md) needs it too.
- Without any right, a function can loop forever, take all memory and stack, `exit` with 0, or panic. A panic writes its message to standard error as it is, with the control characters of a terminal in it.
- Without any right it also learns two facts of the run: where values stand, from `c.Memory`'s pointer, which differs between runs, and how many cores there are, from `parallel.cores()`.

What comes with a right:

- **A lent right makes new ones.** From `&fs.Dir` you get your own `Dir` of the same place or below, from `&net.Net` a `Host`. They can be kept where the signature has room: in the result, also behind an interface, or in a `&mut` or a `Shared` that was handed over.
- **A directory is what is in it.** A link that leads out is refused, but a hard link is the file itself. With `Writer` one can leave a link for another program, which may follow it anywhere.
- **Files and waiting tell the time.** A file has the time it was written, a wait has a timeout, and `temp_dir` has a random name. So `fs` and `tasks` stand in for a clock and, in part, for a random source.
- **A host is a name**, looked up at each connection. Whoever answers for the name decides which machine that is, unless the `Net` is [`public`](../library/network/net.md#a-part-of-the-network).
- **`sys.net` as a whole reaches the services of this machine**, also those that believe everybody who gets there. Lend [`net.only(..)`](../library/network/net.md#a-part-of-the-network) or a `net.Host`. The sockets of Docker or `ssh-agent` are files, and belong to `fs`.
- **Streams reach the terminal** as bytes, so they can send it any command it takes.
- `sys.env` is all variables, secrets among them. Hand over a value instead, or [`sys.env.only(&names)`](../library/system/less.md).
- A type that wraps a right to narrow it keeps it `priv`, or whoever gets a value of that type uses the field.

## Threads
The same idea splits threads in two.

Using all cores gives the same result as using one, so [`std.parallel`](../library/concurrency/parallel.md) is a plain function. What it runs may not hold a file or a connection, because then the order would show.

Waiting for the world does not give the same result each time. So [`sys.tasks`](../library/concurrency/tasks.md) comes from `System`, like the clock. There is no `async`: a function that waits looks like any other, and you don't need two versions of a library.
