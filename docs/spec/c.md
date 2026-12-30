# std.c

A function without a body is one of a C library. The attribute in front says which:

```parts
pub(package)

use std.c

z := c.library("z", version = "1")

@z
pub crc32: (before: u32, bytes: int, count: u32) -> u32
@z.named("adler32")
pub adler: (before: u32, bytes: int, count: u32) -> u32
```

It is called like any other function. **A program for Linux cannot call C yet**, only one for macOS and Windows.

| Value | Is |
|---|---|
| `c.library(name, version = "")` | the library with this name, under the file name that each system gives it: `libz.so.1`, `libz.1.dylib`, `z.dll`. `c` and `m` are the ones that come with the system |
| `c.Library(file)` | the library in this file |
| `z.named("crc32_z")` | the same library, for a function that is called otherwise there |

What goes there and comes back is an integer, a float, a `bool`, or a record with one such field. A function that gives nothing back gives `()`. An `int` of C is an `i32` here, and an address an `int`.

C can do whatever the process can. So only a file that begins with `pub(..)` calls it, in a [package](packages.md#rights) whose line says `raw = True`. It is not called while compiling.
