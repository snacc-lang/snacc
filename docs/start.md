# Start

From nothing to a program that runs, and what to do when it doesn't.

## Install
On Linux and macOS:

```sh
curl -fLO https://snacc.bar/install.sh
less install.sh  # what it does
sh install.sh
```

On Windows, in PowerShell:

```sh
irm https://snacc.bar/install.ps1 -OutFile install.ps1
more install.ps1
powershell -ExecutionPolicy Bypass -File install.ps1
```

The script takes the file for your machine, compares its hash, and puts it into `~/.local/bin`, or `%LOCALAPPDATA%\snacc` on Windows. The hash finds a broken download, but not somebody who changed both. For that, ask [who built it](contributing/releases.md#checking-a-file).

You can also [build it yourself](contributing/building.md), on Linux.

To update, run the script of the newer version. To remove snacc, delete that file and the cache: `~/.cache/snacc`, `$XDG_CACHE_HOME/snacc` when that is set, or `%LOCALAPPDATA%\snacc` on Windows.

## First program
```sh
snacc package new hello  # makes hello/main.sn
snacc run hello          # hello world
snacc test hello         # 1 passed
snacc build hello        # the executable hello/hello, about 20 kB
```

This is what `new` writes:

```test
greeting := (name: str) -> str { "hello {name}" }

main := (sys: System) {
    sys.stdout.print(greeting("world"))
}

test "a greeting has the name in it" {
    greeting("snacc") == "hello snacc"
}
```

A program starts at `main`. `sys` is its access to the outside: output, files, network, clock. A function that doesn't get `sys`, or a part of it, can't reach any of them.

A single file works too: `snacc run notes.sn`.

## When the compiler says no
It tells you where, what is wrong and why, and often what to write instead. Here a sum was meant to grow, but names stay as they are unless you say `mut`:

```refused
main.sn:3:30: cannot change immutable `total` [change.name.immutable]
  3 |     for price in [3, 4, 5] { total += price }
    |                              ^^^^^
  declared here
    2 |     total := 0
      |     ^^^^^
  try: use `mut`
    2 |     mut total := 0
```

`main.sn:3:30` is line 3, column 30. The marks below the line point at the causes. The word in brackets is a code, and `snacc explain change.name.immutable` shows a short program with the same mistake. More about codes in [refusals](language/refusals.md).

`snacc check .` reports errors and more without building. With an [editor](tools/editors.md) set up you see them while you type.

## When a program panics
An index out of range, an overflow or `panic` ends the program with code 101, the reason and the calls that led there:

```parts
main := (sys: System) {
    xs := [1, 2, 3]
    at := sys.args().len() + 3
    sys.stdout.print("{xs[at]}")
}
```
```sh
$ snacc run p.sn
panic: index 3 out of bounds: length 3 [index.item.bounds]
  p.sn:4:26 in main
```

The first line is where it happened, and each line below called the one above. A panic is a mistake in the program, so you can't catch one. What can fail for a normal reason, like a missing file, gives you a `Result` or an `Option`: [errors](language/errors.md).

## Next
- The [tour](tour.md) shows the language and ends in a small program.
- [From Rust, Go, Python or C](guide/coming.md) says what your habits are called here, and [common mistakes](guide/mistakes.md) what the compiler refuses most.
- The [guide](guide/README.md) has the things that programs do all day: files, command lines, JSON, HTTP, tests.
