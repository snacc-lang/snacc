# Commands

`snacc` is one program with a command for each job. The ones you need most, run in the directory of your program:

```sh
snacc run .     # compile and run
snacc check .   # find errors and warnings
snacc test .    # run the tests
snacc format .  # format the source files
```

`snacc COMMAND --help` lists all options. `PATH` is a package directory, a file, or `-` for stdin, and defaults to `.`.

A file in a subfolder belongs to the program above it, as in an editor: the closest directory above with a `main.sn` or a `package.sn`. So `snacc test screen/view.sn` finds the modules that `view.sn` uses from there, and says which program it took. A file with neither file in its folder or above stands alone, and so does one with a `main` of its own.

## Everyday

| Command | |
|---|---|
| `snacc run PATH [ARGUMENT...]` | compile and run |
| `snacc check PATH...` | report errors and what the [checks](checks.md) find |
| `snacc test PATH...` | run [tests](testing.md) |
| `snacc build PATH` | compile to a program |
| `snacc format PATH...` | format source files. `--check` only lists them |
| `snacc repl` | type expressions one by one: [REPL](#repl) |
| `snacc eval EXPRESSION` | run an expression and print its value |
| `snacc doc NAME..` | show the [documentation](doc.md) of modules, types or functions |
| `snacc explain CODE` | explain an error, panic or check, with an example. The start of a code lists all that begin so |
| `snacc bench PATH [ARGUMENT...]` | measure a program that calls [`std.bench`](bench.md), and show what changed since its last run |

- **`run` and `bench`**: what follows the path goes to the program, without a `--` right after the path.
- **`check`, `test` and `format`** take several paths. For `check` and `test` each is a program of its own, so `snacc check examples/*.sn` looks at a directory of small programs without a `main.sn`.
- **`run`, `build` and `test`** say in one line how many warnings and notes `snacc check` has for the program. Only when their messages go to a terminal, and not with `-q` or `--json`: scripts get what they got before.
- **`check`**: `--list` shows all checks, also of a program that is refused, but then without the rules of its package. `--only` picks some, `--fix` applies unambiguous suggestions and `--strict` fails on notes too. `--errors` is faster: it only reports what is refused before constants are computed. `--target` checks for another system.
- **`test`**: `--only NAME` and `--skip NAME` filter, by the whole name with `--exact`. `--shard 1/4` runs a part and `--list` runs none. `--timeout TIME` limits each test, `--repeat TIMES` finds flaky ones and `--slowest COUNT` shows where time goes. `--accept` writes [expected texts](testing.md#expected-texts-in-files) and `--junit FILE` a report for CI. `--coverage` shows [what ran](testing.md#coverage), and `--lcov FILE` writes that for tools. `--fuzz TIME` searches for [values that fail](fuzzing.md). `--secrets` shows that no secret changes [how long a program takes](secrets.md).
- **`build`**: `--out FILE`, `--target TARGET`, `--level LEVEL`, `--tests` for the test program, `--debug` adds the lines, names and frames that `gdb`, `lldb` and `perf` read.
- **`eval`**: `std.lists`, `maps`, `numbers`, `sort`, `strings` and `time` are there, `--use MODULE` adds one, and `sys` is the system.
- **`doc`**: `--of PATH` documents a package. `--private` adds what is not `pub`, `--all` shows every name of every module, and with `--json` also what kind of thing it is, its file and its line. `--html DIR` writes a website with links and search, for the library or a package. `--guide FILE` adds that Markdown page and all it links to. A link to a file that is no Markdown stays as plain text. Pages are read only from below the current directory or that of `FILE`, also through a symlink.

`--guard` on `run`, `build` and `test` checks every use of an address by [`raw`](../language/raw.md#--guard), and says where the memory was allocated and freed.

`-w` or `--watch` on `run`, `build`, `check` and `test` does the command again when a file of the package changes. For `run` put it before the path: `snacc run --watch .`. A change of a file that is no source counts only once the command has finished, since the program may have written it; `run` and `test` then begin again when the program holds that file with `use`. A mistake is said first and nothing is built. `run` ends the old program and all that it started before the new one begins. `test` runs every test each time, since one can reach the outside through C or `raw`, and those that failed last first. A line says when it waits, with the time that the round took.

At a terminal, `build`, `run`, `test` and `bench` name the stage that works until it is done. Piped output and `-q` have no such line.

Programs use the `core` and `std` built into `snacc`. To change the library, write a copy with `snacc util library` and use it with `--library DIR`.

## REPL

```sh
> xs := [3, 1, 2]
> xs.sorted()
[1, 2, 3]  List(int)
> f := (n: int) -> int { xs[n] * 2 }
> f(0)
6  int
```

`snacc repl` has colors, completion and history. Each entry is a program of its own, with `sys` in it, so a refusal or panic only ends that entry, and nothing it changed stays. The modules of `eval` are there, and `use std.fs` brings another. `:help` lists what the prompt takes itself, and `:quit` leaves.

- What names or changes a value is run again before each later entry. What only shows a value runs once. So `text := fs.read_str(&sys.fs, "a.txt")?` reads the file every time, and `sys.fs.remove("a.txt")?` removes it once.
- A name defined again replaces the first, and everything that uses it sees the new one.
- When input is not a terminal, it runs up to the first mistake.

## Packages

See [packages](packages.md) for `package.sn`.

| Command | |
|---|---|
| `snacc package new DIR` | create a program, or with `--owner` a package for others |
| `snacc package add PACKAGE` | add a dependency, or a directory of yours, or change a version |
| `snacc package remove NAME` | remove dependencies |
| `snacc package update` | update dependencies. `--check` lists those with something newer and writes nothing. It ends with 1 when `update` would change something |
| `snacc package check` | check and test a package, and say what is missing for a [release](packages.md#release-a-package) |
| `snacc package fetch` | download dependencies |
| `snacc package tree` | show the dependencies |
| `snacc package settings PATH` | show the [build settings](packages.md#settings) and where each comes from |

`tree` shows each dependency with what it uses below it, its version and source, what its functions [take](packages.md#rights) to touch something, and whether it or one below it has `raw`. Those no other uses are at the top, and `(*)` marks one whose uses are listed further up. `--json` gives one object for each, with its `uses`, commit and hash. `takes` is `null` where a package could not be read.

## Editor queries

The [editors](editors.md) use these. All take `--json`.

| Command | |
|---|---|
| `snacc query names PATH` | resolve names |
| `snacc query complete PATH --at FILE:LINE:COLUMN` | completions at a position |
| `snacc query call PATH --at FILE:LINE:COLUMN` | signature of the enclosing call |
| `snacc query modules PATH` | list modules, sizes and imports |

For `query names`: `--at FILE:LINE:COLUMN` finds references, adding `--type` gives the definition of its type, and `--implementations` gives the types that fit an interface, or the interfaces a type fits. `--defined` lists definitions, `--target` looks at the files of another system.

## Profiling

All take `--json`.

| Command | |
|---|---|
| `snacc profile cpu PATH` | where time goes, with `perf`: the top 20 functions, `--all` for every one. Ctrl-C ends a program that runs on, such as a server, and shows what was seen so far |
| `snacc profile memory PATH` | which calls hold the [memory at its peak](#memory) |
| `snacc profile size PATH` | code size. `--why NAME` says who needs a function |

### Flame graphs

`snacc profile cpu --flame flame.svg PATH` writes one SVG file that any browser shows, in light or dark. Each frame is a function on top of its caller, as wide as its share of the cycles. Hover to see its name and shares, and use the browser's search to find names. It has no script, so there is no zoom. Put the option before the path, since what follows the path goes to the program.

- `perf` follows calls by the DWARF that `--debug` writes. So an inlined function has its own frame, and the table calls it `(inlined)`.
- 8 KB of the stack are kept per sample, and `--stack` sets up to 64. A sample with more stands under a frame `(cut)`, and the command says how much that is.
- Where `perf` may not look at a program, its own message says what to change.

### Timeline

`snacc profile cpu --timeline tasks.json PATH` writes what each thread did when, for [Perfetto](https://ui.perfetto.dev): one track per thread, with the call stack. It uses the samples of a flame graph, so a waiting or sleeping thread leaves a gap, and anything shorter than the time between samples may be missing. `--rate` takes more samples.

### Memory

`snacc profile memory PATH -- ARGS` runs the program and shows what it held at its peak. For each call that allocated, you get the bytes, their share, the number of pieces and the calling functions. A call in the library counts for the line in your program that led there. `--all` shows every row, and `--json` gives them as lines.

The program counts exactly, not by samples. A piece counts with the bytes it takes, which can be more than asked for. Not counted are stacks, constants in the program, and freed memory the allocator keeps, so the system shows more. The last 16 calls of each piece are known. Counting takes time, most with many threads. A program ended by a signal reports nothing. Other programs contain none of this.

## Debugging

A look into the compiler. `--set inline=0` turns inlining off, here and for `build`, `run` and `test`.

| Command | |
|---|---|
| `snacc debug why PATH` | inlining and register allocation |
| `snacc debug assembly PATH` | machine code beside its source. `--function NAME` for one. Needs `objdump` |
| `snacc debug time PATH` | time of each compiler stage, for what `build` does. With `--json`, `beside` says how many functions were written on several cores, and how many of them twice |
| `snacc debug constants PATH` | how each constant was computed: by a program, or by the slower evaluator and why |
| `snacc debug passes PATH` | size and time of each pass |
| `snacc debug tokens PATH`, `snacc debug tree PATH` | tokens, syntax tree |
| `snacc debug steps PATH`, `snacc debug form PATH` | stack code, SSA form |

To debug your own program with `gdb` or `lldb`, see [debugging](debugging.md).

## Setup

| Command | |
|---|---|
| `snacc util bindings HEADER LIBRARY` | print declarations of a C header for [`std.c`](bindings.md) |
| `snacc util completion SHELL` | generate shell completions, which also know the tests and functions of your program |
| `snacc util info` | version, system, CPU and paths, for a bug report |
| `snacc util library DIR` | write `core` and `std` without tests to a directory, for `--library DIR` |
| `snacc lsp` | start the language server for an [editor](editors.md) |

## Common options

| Option | |
|---|---|
| `--color auto\|always\|never` | colors. `auto` uses them when a terminal reads |
| `-q`, `--quiet` | only results and problems, no progress or what was done |
| `--json` | one object per line instead of a table, with bytes and nanoseconds, where there is a result |
| `SNACC_LINKS` (environment) | where a click on a location leads, as in `zed://file{path}:{line}:{column}`, or `off`. Unset, a terminal with links opens the file. The code of an error opens [its page](https://snacc.bar/manual/errors/) |
