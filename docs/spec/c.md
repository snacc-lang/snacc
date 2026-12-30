# std.c

A function without a body is one of a C library. The attribute in front says which:

```parts
pub(acorn)

use std.c

z := c.library("z", version = "1")

@z
pub crc32: (before: u32, bytes: int, count: u32) -> u32
@z.named("adler32")
pub adler: (before: u32, bytes: int, count: u32) -> u32
```

It is called like any other function, and what `printf` and others hold back is written when the program ends.

| Value | Is |
|---|---|
| `c.library(name, version = "")` | the library with this name, under the file name that each system gives it: `libz.so.1`, `libz.1.dylib`, `z.dll`. `c` and `m` are the ones that come with the system |
| `c.Library(file)` | the library in this file |
| `z.named("crc32_z")` | the same library, for a function that is called otherwise there |

What goes there and comes back is an integer, a float, a `bool`, or a record of these. A function that gives nothing back gives `()`. An `int` of C is an `i32` here.

## Records
A record with one field is what is in it, so a handle or a size can have a type of its own. One with more goes by value, as the rules of the system say: in registers, on the stack or by its address. It is laid out in the order of its fields, as in `c.Memory`, and can have records in it:

```parts
Parts := (quot: i32, rem: i32)

@c.library("c")
div: (n: i32, by: i32) -> Parts
```

## Callbacks
A parameter with the type of a function takes a function by its name:

```parts
@c.library("c")
qsort: (
    at: c.Pointer(i32)
    count: int
    size: int
    compare: (c.Pointer(i32), c.Pointer(i32)) -> i32
) -> ()

rising := (a: c.Pointer(i32), b: c.Pointer(i32)) -> i32 { a.read() - b.read() }

pub sorted := (all: List(i32)) -> List(i32) {
    memory := c.Memory.from(&all)
    qsort(memory.pointer(), memory.len(), 4, rising)
    memory.list()
}
```

- The function stands outside of all functions and has no type parameters. C holds an address and nothing else, so what a closure captures would not be there.
- What it takes and gives back is a number, a `bool`, a `c.Pointer` or another record with one such field, and `()` for what it gives back.
- A function of C that takes one is only called by its name. It is no value.
- C has to call it on a thread of the program. On a thread that C made itself the program stops.
- A panic ends the program as everywhere. Its trace ends at the callback.

## Memory
C takes most things by their address:

```parts
Point := (x: i32, y: f64)

@c.library("shapes")
move: (points: c.Pointer(Point), count: int) -> i32

pub moved := (all: &List(Point)) -> List(Point) {
    memory := c.Memory.from(all)
    _ = move(memory.pointer(), memory.len())
    memory.list()
}
```

| Value | Is |
|---|---|
| `c.Memory.new(count = 1)`, `c.Memory.from(&list)` | room for so many values, laid out as in C and 0 at first, with `get(i = 0)`, `set!(&value, i = 0)`, `len()`, `list()` and `pointer()`. It is also what a function gets that gives something back through an address |
| `c.Text.from(&text)` | a string with a 0 at its end, `None` when there is one inside |
| `c.Pointer(T)` | the address of a `T`, with `at(i)`, `is_null()` and `c.Pointer.null()` |
| `p.read()`, `p.write(&value)`, `c.read_str(p)` | what stands there. Nobody knows whether it still does, so only a file that may use `raw` can ask |
| `c.Long.from(n)`, `n.int()` | a `long`, which has 32 bits on Windows and 64 elsewhere |

A pointer does not keep what it leads to: the `c.Memory` or `c.Text` has to have a name that lasts until C is done with it. Arrays in a record, unions, bit fields, packed records and variadic functions such as `printf` are not supported. Some systems call those another way, so do not declare one.

## Who may
C can do whatever the process can. So only a file that begins with `pub(..)` calls it, in a [package](packages.md#rights) whose line says `raw = True`. It is not called while compiling.

`pub(raw)` in front of a definition or a method shows it only to files that may use `raw`, of any package.

## Linux
A program that calls C is loaded by the system, with its libraries. All others stay one file that needs nothing. The target says which C library the system has: `x86_64-linux` is glibc, and `--target x86_64-linux-musl` is musl, as on Alpine.
