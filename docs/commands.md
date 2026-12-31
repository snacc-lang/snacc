# Commands

`snacc COMMAND --help` lists all options. `PATH` is a package directory, a file, or `-` for stdin. It defaults to `.`.

Programs use the `core` and `std` built into `snacc`. `--library DIR` takes them from a copy instead, which `snacc util library` writes, for changing the library itself.

| Command | |
|---|---|
| `snacc run PATH [ARGUMENT...]` | compile and run. What follows the path is for the program, without the first `--` |
| `snacc bench PATH [ARGUMENT...]` | measure a program that calls [`std.bench`](spec/bench.md), and say what changed since its last run |
| `snacc eval EXPRESSION` | run an expression and print its value. The usual modules of `std` are there, and `--use MODULE` adds one. `sys` is the system |
| `snacc repl` | run one expression after the other, with colors, completion and a history: [below](#repl) |
| `snacc check PATH` | report errors, and what the [checks](spec/checks.md) find: `--list` has them all, `--only` picks some, `--fix` applies unambiguous suggestions, `--strict` fails on notes too, `--errors` says only what is refused, which is sooner, and `--target` checks for another system |
| `snacc test PATH` | run tests. `--only NAME` filters, `--list` runs none, `--timeout TIME` limits each, `--repeat TIMES` finds those that fail by chance, `--coverage` says [what they ran](spec/testing.md#coverage) and `--lcov FILE` writes that for tools, `--slowest COUNT` shows where the time goes, and `--junit FILE` writes a report for CI |
| `snacc build PATH` | compile. `--out FILE`, `--target TARGET`, `--level LEVEL`, `--tests` for the test binary, `--debug` with the lines, names and frames that `gdb`, `lldb` and `perf` read |
| `snacc format PATH` | format source files, `--check` only lists them |
| `snacc doc NAME` | document a module, type or function. `--of PATH` for a package. `--html DIR` writes a website with links and a search, for the library or a package. `--guide FILE` adds that page of Markdown and all that it links to |
| `snacc explain CODE` | explain an error, a panic or a check, with an example. The beginning of a code lists all of them |

`--guard` on `run`, `build` and `test` checks each use of an address by [`raw`](spec/raw.md#--guard), and says where the memory was allocated and freed.

`-w` or `--watch` on `run`, `check` and `test` runs the command again when a file of the package changes, and ends a program that still runs. For `run` it stands before the path, `snacc run --watch .`, since what follows the path is for the program. A change of a source always counts, and one of any other file once the command is done, since the program can have written it.

## REPL
```
> xs := [3, 1, 2]
> xs.sorted()
[1, 2, 3]  List(int)
> f := (n: int) -> int { xs[n] * 2 }
> f(0)
6  int
```

Each entry is a program of its own with `sys` in it, so a refusal or a panic ends only that one, and nothing that it changed stays. What names a value or changes one is worked out again in front of whatever comes later. What only shows a value runs once. So `text := fs.read_str(&sys.fs, "a.txt")?` reads the file each time, and `sys.fs.remove("a.txt")?` removes it once.

A name that comes again takes the place of the first one, and all that uses it sees the new one. When the input is no terminal, it is run up to the first mistake.

## Packages
See [packages](spec/packages.md) for `package.sn`.

| Command | |
|---|---|
| `snacc package new PATH` | create a package |
| `snacc package add NAME URL` | add a dependency or change its version |
| `snacc package remove NAME` | remove a dependency |
| `snacc package update` | update dependencies. `--check` lists those with something newer and writes nothing |
| `snacc package tree` | the dependencies, each with what it uses below it, where it is from and at which commit. At the top is what no other uses, and `(*)` marks one whose uses stand further up. `--json` gives one object for each, with its `uses` |
| `snacc package fetch` | download dependencies |
| `snacc package settings PATH` | [settings](spec/packages.md#settings) of the build, and where each comes from |

## Queries
The [editors](editors.md) use these. All take `--json`.

| Command | |
|---|---|
| `snacc query names PATH` | resolve names. `--at FILE:LINE:COLUMN` for references, with `--type` for the definition of its type, with `--implementations` for the types that fit an interface or the interfaces that a type fits. `--defined` for definitions, `--target` for the files of another system |
| `snacc query complete PATH --at FILE:LINE:COLUMN` | completions at a position |
| `snacc query call PATH --at FILE:LINE:COLUMN` | signature of the enclosing call |
| `snacc query modules PATH` | list modules, sizes and imports |

## Profiling
What a program costs. All take `--json`.

| Command | |
|---|---|
| `snacc profile cpu PATH` | where the time goes, with `perf`: the 20 functions with the most, `--all` shows every one. `--flame FILE` writes a [flame graph](#flame-graphs) |
| `snacc profile memory PATH` | which calls hold the memory [when the program holds the most](#memory) |
| `snacc profile size PATH` | code size. `--why NAME` says who needs a function |

## Debugging
A look into the compiler. `--set inline=0` turns inlining off, for these and for `build`, `run` and `test`.

| Command | |
|---|---|
| `snacc debug why PATH` | inlining and register allocation |
| `snacc debug assembly PATH` | machine code beside its source. `--function NAME` for one. It needs `objdump` |
| `snacc debug time PATH` | time of each compiler stage. With `--json`, `beside` says how many functions were written on several cores, and how many of them twice |
| `snacc debug constants PATH` | how each constant was worked out: by a program, or by the slower evaluator and why |
| `snacc debug passes PATH` | size and time of each pass |
| `snacc debug tokens PATH`, `snacc debug tree PATH` | tokens, syntax tree |
| `snacc debug steps PATH`, `snacc debug form PATH` | stack code, SSA form |

### Flame graphs
`snacc profile cpu --flame flame.svg PATH` writes one SVG file that any browser shows, in light or dark. Each frame is a function, as wide as its share of the cycles, on the one that called it. The pointer over it says its name and shares, and the search of the browser finds names. It has no script, so nothing zooms. What follows the path is for the program, so the option stands before it.

`perf` follows the calls by the DWARF that `--debug` writes, so a function that is written out where it is called has a frame of its own, and the table calls it `(inlined)`. Of each sample 8 KB of the stack are kept, `--stack` sets up to 64. A sample that had more stands under a frame `(cut)`, and the command says how much that is. Where `perf` may not look at a program, its own message says what to change.

### Variables
`--debug` alone changes no code, so a debugger has no values to show: `info args` and `info locals` may say nothing. `--set debug.variables=1` with `--debug` keeps each parameter and named local in its own place of the frame, and `gdb` and `lldb` show them by name, with their parts: `print point.x`, `print *shape` for a reference. A variable is seen from its line to the end of its block. What has moved out still shows the bytes that it had. Not shown are what a closure captured and constants. Text shows its `bytes` and `len`, a list its `items`, `len` and `room`, a variant its `tag` and the fields of that variant. `lldb` does not read the last part of that: there the bytes of text are at `*(char**)&word`, the items of a list of `int` at `*(long**)&numbers`, and the fields of a `Circle` in `*(Circle*)&shape`. The program is slower, so this is for finding a mistake, not for measuring.

### Timeline
`snacc profile cpu --timeline tasks.json PATH` writes what each thread did when, which [Perfetto](https://ui.perfetto.dev) opens: a track for each thread, with the functions on top of each other as they called. It is made of the samples of a flame graph, so a thread that waits or sleeps leaves a gap, and what took less than the time between two samples may not show. `--rate` takes more.

### Memory
`snacc profile memory PATH -- ARGS` runs the program and shows what it held at the moment when it held the most: for each call that asked for memory the bytes, their share, how many pieces they are, and the functions around it. A call in the library counts for the one in your program that led there. `--all` shows every row, and `--json` gives them as lines.

The program counts exactly, not by samples. A piece counts with the bytes that it takes, which can be more than was asked for. Not in it are stacks, constants in the program, and freed memory that the allocator keeps, so the system shows more. The last 16 calls are known of each piece. Counting takes time, most of it with many threads. A program that a signal ends says nothing. No other program has any of this in it.

## For all of them

| Option | |
|---|---|
| `--color auto\|always\|never` | colors, `auto` when a terminal reads it |
| `-q`, `--quiet` | results and problems only, without what was done and how far it is |
| `SNACC_LINKS` in the environment | where a click on a place leads, as in `zed://file{path}:{line}:{column}`, or `off`. Without it a terminal that knows links opens the file |
| `--json` | one object a line instead of a table, with bytes and nanoseconds, where there is a result |

## Setup

| Command | |
|---|---|
| `snacc util bindings HEADER LIBRARY` | print the declarations of a C header for [`std.c`](spec/c.md#from-a-header) |
| `snacc util completion SHELL` | generate shell completions |
| `snacc util info` | version, system, CPU and paths, for a bug report |
| `snacc util library DIR` | write `core` and `std` without their tests to a directory, for `--library DIR` |
| `snacc lsp` | start the language server for an [editor](editors.md) |
