# Commands

`snacc` is one program with a command for each job. The ones you need most, run in the directory of your program:

```sh
snacc run .        # compile and run
snacc check .      # find errors and warnings
snacc test .       # run the tests
snacc format .     # format the source files
```

`snacc COMMAND --help` lists all options. `PATH` is a package directory, a file, or `-` for stdin, and defaults to `.`.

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
| `snacc doc NAME` | show the documentation of a module, type or function |
| `snacc explain CODE` | explain an error, panic or check, with an example. The start of a code lists all that begin so |
| `snacc bench PATH [ARGUMENT...]` | measure a program that calls [`std.bench`](bench.md), and show what changed since its last run |

- **`run` and `bench`**: what follows the path goes to the program, without the first `--`.
- **`check`, `test` and `format`** take several paths. For `check` and `test` each is a program of its own, so `snacc check examples/*.sn` looks at a directory of small programs without a `main.sn`.
- **`check`**: `--list` shows all checks, `--only` picks some, `--fix` applies unambiguous suggestions, `--strict` fails on notes too, `--errors` only reports what is refused (faster), `--target` checks for another system.
- **`test`**: `--only NAME` and `--skip NAME` filter, `--shard 1/4` runs a part, `--accept` writes [expected texts](testing.md#expected-texts-in-files), `--list` runs none, `--timeout TIME` limits each test, `--repeat TIMES` finds flaky ones, `--coverage` shows [what ran](testing.md#coverage), `--lcov FILE` writes that for tools, `--fuzz TIME` searches for [values that fail](fuzzing.md), `--slowest COUNT` shows where time goes, `--junit FILE` writes a report for CI.
- **`build`**: `--out FILE`, `--target TARGET`, `--level LEVEL`, `--tests` for the test program, `--debug` adds the lines, names and frames that `gdb`, `lldb` and `perf` read.
- **`eval`**: the usual modules of `std` are available, `--use MODULE` adds one, and `sys` is the system.
- **`doc`**: `--of PATH` documents a package. `--all` shows every name of every module, and with `--json` also what kind of thing it is, its file and its line. `--html DIR` writes a website with links and search, for the library or a package. `--guide FILE` adds that Markdown page and all it links to. A link to a file that is no Markdown stays as plain text.

`--secrets` on `test` shows that no secret changes [how long a program takes](secrets.md).

`--guard` on `run`, `build` and `test` checks every use of an address by [`raw`](../language/raw.md#--guard), and says where the memory was allocated and freed.

`-w` or `--watch` on `run`, `build`, `check` and `test` does the command again when a file of the package changes. For `run` put it before the path: `snacc run --watch .`. A change of a file that is no source counts only once the command has finished, since the program may have written it; `run` and `test` then begin again when the program holds that file with `use`. A mistake is said first and nothing is built. `run` ends the old program and all that it started before the new one begins. `test` runs every test each time, since one can reach the outside through C or `raw`, and those that failed last first.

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

`snacc repl` has colors, completion and history. Each entry is a program of its own, with `sys` in it, so a refusal or panic only ends that entry, and nothing it changed stays.

- What names or changes a value is run again before each later entry. What only shows a value runs once. So `text := fs.read_str(&sys.fs, "a.txt")?` reads the file every time, and `sys.fs.remove("a.txt")?` removes it once.
- A name defined again replaces the first, and everything that uses it sees the new one.
- When input is not a terminal, it runs up to the first mistake.

## Packages

See [packages](packages.md) for `package.sn`.

| Command | |
|---|---|
| `snacc package new NAME` | create a program, or a package for others with `OWNER/NAME` |
| `snacc package add PACKAGE` | add a dependency, or a directory of yours, or change a version |
| `snacc package remove NAME` | remove dependencies |
| `snacc package update` | update dependencies. `--check` lists those with something newer and writes nothing. It ends with 1 when `update` would change something |
| `snacc package check` | check and test a package, and say what is missing for a [release](packages.md#release-a-package) |
| `snacc package fetch` | download dependencies |
| `snacc package tree` | show the dependencies |
| `snacc package settings PATH` | show the [build settings](packages.md#settings) and where each comes from |

`tree` shows each dependency with what it uses below it, its version and source. Those no other uses are at the top, and `(*)` marks one whose uses are listed further up. `--json` gives one object for each, with its `uses`, commit and hash.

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
| `snacc profile cpu PATH` | where time goes, with `perf`: the top 20 functions, `--all` for every one |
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
| `snacc debug time PATH` | time of each compiler stage. With `--json`, `beside` says how many functions were written on several cores, and how many of them twice |
| `snacc debug constants PATH` | how each constant was computed: by a program, or by the slower evaluator and why |
| `snacc debug passes PATH` | size and time of each pass |
| `snacc debug tokens PATH`, `snacc debug tree PATH` | tokens, syntax tree |
| `snacc debug steps PATH`, `snacc debug form PATH` | stack code, SSA form |

### Variables

`--debug` alone changes no code, so a debugger may show no values: `info args` and `info locals` may say nothing. With `--set debug.variables=1` as well, each parameter and named local keeps its own place in the frame. `gdb` and `lldb` then show them by name, with their parts: `print point.x`, or `print *shape` for a reference. The program is slower, so use this to find a mistake, not to measure.

- A variable is visible from its line to the end of its block. One that has moved out still shows its old bytes.
- Closure captures and constants are not shown.
- Strings show `bytes` and `len`, lists `items`, `len` and `room`, variants `tag` and their fields.
- `lldb` cannot read that last part. There the bytes of a string are at `*(char**)&word`, the items of a list of `int` at `*(long**)&numbers`, and the fields of a `Circle` in `*(Circle*)&shape`.

## Setup

| Command | |
|---|---|
| `snacc util bindings HEADER LIBRARY` | print declarations of a C header for [`std.c`](bindings.md) |
| `snacc util completion SHELL` | generate shell completions |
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
