# Start

From nothing to a program that runs, and what to do when it doesn't. It takes about five minutes.

## Install
You need Linux on x86-64 or 64-bit ARM, `sh` and `gzip`:

```sh
git clone https://github.com/snacc-lang/snacc
cd snacc && ./build
cp bin/snacc ~/.local/bin/     # or anywhere on your PATH
```

`./build` starts from a small compiler in `release/seed/` and lets it compile the current one ([how](contributing/building.md)). The result is one file with everything in it. Downloads for Linux, Windows and macOS come with the first release.

To update, put a newer file in its place. To remove snacc, delete that file and `~/.cache/snacc`.

## First program
```sh
snacc package new hello    # makes hello/main.sn
snacc run hello    # hello world
snacc test hello   # 1 passed
snacc build hello  # the executable hello/hello, about 21 kB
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
- The [tour](tour.md) is the language in ten short examples.
- [From Rust, Go, Python or C](guide/coming.md) says what your habits are called here, and [common mistakes](guide/mistakes.md) what the compiler refuses most.
- The [guide](guide/README.md) has the things that programs do all day: files, command lines, JSON, HTTP, tests.
