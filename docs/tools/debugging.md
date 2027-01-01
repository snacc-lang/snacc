# Debugging

A program that panics or runs out of memory or stack says where, with the calls that led there, in
every build and on every system. A trace from a task goes back to where the task began, not to who
started it. For memory that `raw` or C uses wrongly, build with
[`--guard`](../language/raw.md#--guard).

## gdb and lldb

```sh
snacc build --debug --set debug.variables=1 --out app .
gdb ./app
```

`--debug` writes what `gdb`, `lldb` and `perf` read: lines, names, frames and what was inlined. It
is for Linux. For [WebAssembly](wasm.md) it only adds the names of functions. It changes no code, so a debugger shows no values: `info args` and `info locals`
may say nothing. With `--set debug.variables=1` each parameter and named local keeps its own place
in the frame and shows by name. That program is slower, so use it to find a mistake, not to measure.

| To stop | Say |
|---|---|
| at a line | `break main.sn:12` |
| in a function, a method or a closure | `break half`, `break Point.sum`, `break half.closure` |
| at every panic, before the program ends | `break die` |

A function that is inlined everywhere may not be found by name. Break at a line of it then, or
build with `--set inline=0`.

A call into C shows the frames of C above the snacc function that made it. Under a debugger a bad
memory access in C stops right there. Without one it is a panic with a trace.

## Values

`gdb` shows a string as `{bytes = "hello", len = 5}`, a list with its `items`, `len` and `room`,
and a variant as `{tag = Some, Some = {0 = 41}}`. A map keeps its keys in `order.items` and its
values in `stored.items`.

- A list whose items hold a string or a list shows the address of its items. Print them one at a
  time: `print names.items[1]`. `print *names.items@2` shows wrong values.
- A variable is visible from its line to the end of its block. One that has moved out still shows
  its old bytes.
- Closure captures and constants are not shown.

`lldb` cannot read the length of a list or a string where the values stand. There the bytes of a
string are at `*(char**)&word`, the items of a list of `int` at `*(long**)&numbers`, and the fields
of a `Circle` in `*(Circle*)&shape`.

## Tests

Each test runs in a process of its own, so tell `gdb` to follow it. The argument picks tests by
name.

```sh
snacc build --tests --debug --set debug.variables=1 --out tests .
gdb -ex 'set follow-fork-mode child' -ex 'break die' -ex run --args ./tests "a short list"
```

## Core files

A panic ends the program with code 101 and leaves no core file. To keep one, stop at the panic and
write it from `gdb`:

```sh
gdb -batch -ex 'break die' -ex run -ex 'generate-core-file app.core' --args ./app
gdb ./app app.core
```

## Slow programs

[`snacc profile`](commands.md#profiling) shows where time and memory go. `perf` itself reads a
program that is built with `--debug`, and needs `--call-graph dwarf`:

```sh
perf record --call-graph dwarf ./app
perf report
```
