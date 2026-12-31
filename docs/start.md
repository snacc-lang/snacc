# Start

## Install
snacc runs on Linux on x86-64 and 64-bit ARM, and makes programs for Linux, Windows and macOS. It is one file.

```sh
git clone https://github.com/snacc-lang/snacc
cd snacc && ./build     # makes bin/snacc
cp bin/snacc ~/.local/bin/
```

`./build` needs `sh` and `gzip`. It starts from a small compiler in `seed/` and compiles itself. From the first release on there is also a script that fetches a build: see the README.

## First program
```sh
snacc package new hello    # hello/main.sn and a .gitignore
snacc run hello    # hello world
snacc test hello   # 1 passed
snacc build hello  # the executable hello/hello, about 15 kB
```

`new` writes this:

```test
greeting := (name: str) -> str { "hello {name}" }

main := (sys: System) {
    sys.stdout.print(greeting("world"))
}

test "a greeting has the name in it" {
    greeting("snacc") == "hello snacc"
}
```

A program starts at `main`. `sys` is its access to the outside: output, files, network, clock. A function that is not given `sys`, or a part of it, cannot reach any of them.

A single file works too: `snacc run notes.sn`.

## When the compiler says no
A refusal has the place, what is wrong, a code in brackets, why, and often the line as it can be written:

```refused
main.sn:1:43: cannot change immutable `x` [change.name.immutable]
  1 | f := () { mut xs := [1, 2], for x in xs { x = 2 }, _ = xs } // here
    |                                           ^
    |                                      ^^ loop items are read-only unless you loop over `&mut`
  try: loop over `&mut`
    1 | f := () { mut xs := [1, 2], for x in &mut xs { x = 2 }, _ = xs } // here
```

Read it from the top: `main.sn:1:43` is line 1, column 43. The marks under the line are the causes, one for each step back to what you wrote. `snacc explain change.name.immutable` shows a short program that gives the same refusal, and `snacc explain` lists all codes: [refusals](language/refusals.md).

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

Innermost first: line and column, then the function. Nothing carries on with a wrong value, and there are no exceptions to catch. What can fail for a normal reason gives a `Result` or an `Option` instead: [errors](language/errors.md).

## Next
| Page | For |
|---|---|
| [tour](tour.md) | the language in ten short examples |
| [cookbook](guide/README.md) | files, command lines, JSON, HTTP, processes, tests, C |
| [commands](tools/commands.md) | every command and option |
| [spec](language/README.md) | the details |
