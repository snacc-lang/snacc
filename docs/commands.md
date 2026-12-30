# Commands

`snacc COMMAND --help` lists all options. `PATH` is a package directory, a file, or `-` for stdin. It defaults to `.`.

Programs use the `core` and `std` built into `snacc`. `--library DIR` takes them from a copy instead, which `snacc util library` writes, for changing the library itself.

| Command | |
|---|---|
| `snacc new PATH` | create a package |
| `snacc run PATH [ARGUMENT...]` | compile and run. What follows the path is for the program, without the first `--` |
| `snacc eval EXPRESSION` | run an expression and print its value. The usual modules of `std` are there, and `--use MODULE` adds one. `sys` is the system |
| `snacc check PATH` | report errors, and what the [checks](spec/checks.md) find: `--list` has them all, `--only` picks some, `--fix` applies unambiguous suggestions, `--strict` fails on notes too, and `--target` checks for another system |
| `snacc test PATH` | run tests. `--only NAME` filters, `--list` runs none, `--timeout TIME` limits each, `--repeat TIMES` finds those that fail by chance, `--slowest COUNT` shows where the time goes, and `--junit FILE` writes a report for CI |
| `snacc build PATH` | compile. `--out FILE`, `--target TARGET`, `--level LEVEL`, `--tests` for the test binary, `--debug` with the lines, names and frames that `gdb`, `lldb` and `perf` read |
| `snacc format PATH` | format source files, `--check` only lists them |
| `snacc doc NAME` | document a module, type or function. `--of PATH` for a package. `--html DIR` writes a website with links and a search, for the library or a package. `--guide FILE` adds that page of Markdown and all that it links to |
| `snacc explain CODE` | explain an error, a panic or a check, with an example. The beginning of a code lists all of them |

`-w` or `--watch` on `run`, `check` and `test` runs the command again when a file of the package changes, and ends a program that still runs. For `run` it stands before the path, `snacc run --watch .`, since what follows the path is for the program. A change of a source always counts, and one of any other file once the command is done, since the program can have written it.

## Packages
See [packages](spec/packages.md) for `acorn.sn`.

| Command | |
|---|---|
| `snacc acorn add NAME URL` | add a dependency or change its version |
| `snacc acorn remove NAME` | remove a dependency |
| `snacc acorn update` | update dependencies. `--check` lists those with something newer and writes nothing |
| `snacc acorn list` | list dependencies, where they are from and what they use |
| `snacc acorn fetch` | download dependencies |

## Queries
The [editors](editors.md) use these. All take `--json`.

| Command | |
|---|---|
| `snacc query names PATH` | resolve names. `--at FILE:LINE:COLUMN` for references, with `--type` for the definition of its type, with `--implementations` for the types that fit an interface or the interfaces that a type fits. `--defined` for definitions, `--target` for the files of another system |
| `snacc query complete PATH --at FILE:LINE:COLUMN` | completions at a position |
| `snacc query call PATH --at FILE:LINE:COLUMN` | signature of the enclosing call |
| `snacc query modules PATH` | list modules, sizes and imports |

## Debugging
`--set inline=0` turns inlining off, for these and for `build`, `run` and `test`.

| Command | |
|---|---|
| `snacc debug settings PATH` | [settings](spec/packages.md#settings) of the build, and where each comes from |
| `snacc debug why PATH` | inlining and register allocation |
| `snacc debug size PATH` | code size |
| `snacc debug assembly PATH` | machine code beside its source. `--function NAME` for one. It needs `objdump` |
| `snacc debug profile PATH` | profile with `perf` |
| `snacc debug time PATH` | time of each compiler stage |
| `snacc debug constants PATH` | how each constant was worked out: by a program, or by the slower evaluator and why |
| `snacc debug passes PATH` | size and time of each pass |
| `snacc debug tokens PATH`, `snacc debug tree PATH` | tokens, syntax tree |
| `snacc debug steps PATH`, `snacc debug form PATH` | stack code, SSA form |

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
| `snacc util completion SHELL` | generate shell completions |
| `snacc util info` | version, system, CPU and paths, for a bug report |
| `snacc util library DIR` | write `core` and `std` without their tests to a directory, for `--library DIR` |
| `snacc lsp` | start the language server for an [editor](editors.md) |
