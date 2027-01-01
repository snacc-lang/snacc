# std.c

Use `std.c` to call functions of C libraries. A function without a body is a C function, and the attribute above it names the library:

```parts
pub(package)

use std.c

z := c.library("z", version = "1")

@z
pub crc32: (before: u32, bytes: int, count: u32) -> u32
@z.named("adler32")
pub adler: (before: u32, bytes: int, count: u32) -> u32
```

You call it like any other function. Output that `printf` and others still buffer is written when the program ends.

| Value | Is |
|---|---|
| `c.library(name, version = "")` | the library with this name, under the file name each system gives it: `libz.so.1`, `libz.1.dylib`, `z.dll`. `c` and `m` come with the system |
| `c.Library(file)` | the library in this file |
| `z.named("crc32_z")` | the same library, for a function that has another name there |

## Types
You can pass and return integers, floats, `bool`, and records of these. A function that returns nothing returns `()`. A C `int` is an `i32`.

A record with one field is passed as that field, so a handle or a size can have its own type. A C `struct` of one field is a record with `@c.Struct`. A record is passed by value as the system's rules say: in registers, on the stack or by address. It is laid out in the order of its fields, as in `c.Memory`, and can contain records and arrays: see [records of C](c/records.md).

```parts
Parts := (quot: i32, rem: i32)

@c.library("c")
div: (n: i32, by: i32) -> Parts
```

## Callbacks
For a parameter with a function type, pass a function by name:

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

- The function is defined outside of all functions and has no type parameters. C holds only an address, so a closure's captures would be missing.
- Its parameters and result are numbers, `bool`, `c.Pointer` or [records](c/records.md) of them, aligned to at most 16 bytes. It can also return `()`.
- You can only call a C function that takes a callback by its name. You cannot use it as a value.
- C has to call back on a thread of your program. On a thread that C made itself, the program stops, so timers and audio that call from their own thread can't be used.
- Tasks and `parallel` can call C at the same time. Whoever declares a function that is not made for that puts a lock around it, such as a [`Shared`](../concurrency/tasks.md).
- A panic in a callback ends the program as usual. Its trace ends at the callback.

## Variadic functions
For a C function whose declaration ends in `...`, declare the values that your call passes. Put `@c.Variadic` in front of the first one that the header has no name for. All after it are variadic too:

```parts
libc := c.library("c")

@libc
open: (path: c.Pointer(u8), flags: i32, @c.Variadic mode: u32) -> i32
@libc.named("printf")
print_total: (form: c.Pointer(u8), @c.Variadic count: i32, total: f64) -> i32
```

- Another set of values needs another declaration, under its own name.
- **Without `@c.Variadic` the call breaks on some systems only**: macOS on arm64 and Windows pass these values differently.
- C widens values that have no type in the header. So declare an `f32` as `f64`, and a `bool` or a number of 1 or 2 bytes as `i32`. Anything else is refused.
- Nothing checks the values against a format such as `"%d"`, so keep each declaration next to its format.

## Memory
C takes most things by address:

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
| `c.Memory.new(count = 1)`, `c.Memory.from(&list)` | room for that many values, laid out as in C and zero at first. Also use it where a function returns something through an address |
| `get(i = 0)`, `set!(&value, i = 0)`, `len()`, `list()`, `pointer()` | on a `c.Memory`: its values and its address |
| `c.Text.from(&text)` | a string with a 0 at its end, `None` when there is a 0 inside |
| `c.cast(&value)` | the bytes of a value as another type: [unions](c/records.md#unions) |
| `c.Pointer(T)` | the address of a `T`, with `at(i)`, `is_null()` and `c.Pointer.null()` |
| `p.read()`, `p.write(&value)`, `c.read_str(p)` | what the pointer points to. Nobody knows whether it is still there, so only a file that may use `raw` can call these |
| `c.Long.from(n)`, `n.int()`, `c.ULong.from(n)`, `n.u64()` | `long` and `unsigned long`, which have 32 bits on Windows and 64 elsewhere |

**A pointer does not keep its target alive.** Give the `c.Memory` or `c.Text` a name that lasts until C is done with it. Arrays, unions, bit fields and packed records of C are on [their own page](c/records.md). For the other rules see [raw](../../language/raw.md), and use [`--guard`](../../language/raw.md#--guard) to check them while the program runs.

## Other things of C
| To | Write |
|---|---|
| read `errno` after a call that failed, or set it before | `c.errno()` and `c.set_errno(0)` |
| take a global variable of C | `@libc @c.Variable optind: () -> c.Pointer(i32)`, which gives its address |
| call an address, as from `dlsym` or a table of functions | `@c.Indirect area: (at: c.Pointer(u8), of: i32) -> i32` |
| put a function of yours into a record of C | `@c.Address entry: (f: (i32) -> ()) -> c.Pointer(u8)` |
| pass state to a callback | a `c.Pointer` to it, from a `c.Memory` that lives as long as C calls |
| free a string that C made | declare `free: (at: c.Pointer(u8)) -> ()` of `c`. `c.read_str` copies it first |
| give C a string that it keeps | declare `strdup` and give it a `c.Text`, which is yours until the call returns |

A function with `@c.Indirect` or `@c.Address` is in no library, so nothing names one.

## Who may
C can do whatever the process can. So only a file that begins with `pub(..)` calls it, in a [package](../../tools/packages.md#rights) whose line says `raw = True`. You cannot call C at compile time.

`pub(raw)` in front of a definition or a method shows it only to files that may use `raw`, in any package.

## Linux
A program that calls C is loaded by the system, with its libraries. All other programs are one file that needs nothing. The target says which C library the system has: `x86_64-linux` is glibc, and `--target x86_64-linux-musl` is musl, as on Alpine.

## Example
These tests call no library.
```test
use std.c

test "which library" {
    z := c.library("z", version = "1")
    z.named("adler32") == c.Library(z.file, "adler32")
}
test "how a value is passed" { c.Variadic != c.Fixed }
test "memory and pointers" {
    mut memory: c.Memory(i32) = c.Memory.new(2)
    memory.set!(&i32(7), 1)
    memory.len() == 2 and memory.get(1) == i32(7)
    memory.list() == [i32(0), i32(7)]
    c.Memory.from(&[i32(3)]).get() == i32(3)
    start := memory.pointer()
    not start.is_null() and start.at(1).address == start.address + 4
    none: c.Pointer(i32) = c.Pointer.null()
    none.is_null()
}
test "what C reads" {
    text := c.Text.from(&"hi")?
    not text.pointer().is_null()
    c.Long.from(-3).int() == -3
    memory := c.Memory.from(&[c.ULong.from(7)])
    memory.get().u64() == 7
}
```
