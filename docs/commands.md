# Commands

Each one explains itself behind `--help`, also a group: `snacc debug --help`. This page says which one to reach for.

A PATH is a directory with a `main.sn`, a file, or `-` for the input. Without one it is the directory where you are.

## Every day

| Command | Use it to |
|---|---|
| `snacc new NAME` | begin a program in a directory of its own |
| `snacc run PATH` | make a program and start it. What stands behind the path goes to the program |
| `snacc check PATH` | hear what is wrong, and what nobody uses. `--fix` first writes what the messages say to try, wherever there is only one way |
| `snacc test PATH` | run the tests. `--only NAME` takes those with this in their name |
| `snacc build PATH` | make a program that can be started. `--out FILE` says where, `--target` for which machine, `--level v3` that it may use AVX2, `--tests` makes the program that runs the tests, `--symbols` keeps the names for `perf` and `gdb` |
| `snacc format PATH` | give every file the one layout. `--check` only says which files have another one |
| `snacc doc NAME` | read what the library says about a module, a type or a function. `--of PATH` asks a program or a package instead |

## Packages

What is in a `package.sn` and why is in [packages](spec/packages.md).

| Command | Use it to |
|---|---|
| `snacc package add NAME URL` | write a package into `package.sn`, or give it another version |
| `snacc package remove NAME` | take one out |
| `snacc package update` | give packages from an address their newest version |
| `snacc package list` | see which ones there are, and where they come from |
| `snacc package fetch` | get those that are not on this machine |

## Asking about a program

These are what the [editors](editors.md) use. All of them have `--json`, for programs of your own.

| Command | Use it to |
|---|---|
| `snacc query names PATH` | see what each name stands for. `--at FILE:LINE:COLUMN` finds every place that means the same, `--defined` lists what the program defines |
| `snacc query complete PATH` | see what can stand at a place |
| `snacc query call PATH` | see what the call around a place asks for |
| `snacc query modules PATH` | see the files, how large they are and what they use |

## Looking inside

For a program that is slower or larger than it should be, and for work on the compiler.

| Command | Use it to |
|---|---|
| `snacc debug why PATH` | see what was decided about each call and name, like what is written out in place, and the reason |
| `snacc debug size PATH` | see how many bytes each function has |
| `snacc debug profile PATH` | see where a program spends its time. It needs `perf` |
| `snacc debug time PATH` | see how long each stage of the compiler takes |
| `snacc debug passes PATH` | see what each pass leaves of the middle form, and how long it takes |
| `snacc debug tokens PATH`, `snacc debug tree PATH` | see what the lexer and the parser make |
| `snacc debug steps PATH`, `snacc debug form PATH` | see what the generator writes, and the middle form |

`--no-inline` in front of them leaves every call a call.

## Once

| Command | Use it to |
|---|---|
| `snacc util completion SHELL` | get the lines that make a shell complete all of this |
| `snacc util library DIR` | write `core` and `std` as files, to read them or to build with a changed copy: `--library DIR` |
| `snacc lsp` | let an [editor](editors.md) ask |
