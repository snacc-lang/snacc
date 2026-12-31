# Bindings for a C header

`snacc util bindings` prints the declarations of a header once, for a file of the sources:

```sh
snacc util bindings --abi 1 /usr/include/zlib.h z > zlib/zlib.sn
```

```parts
pub ZStream := (
    next_in: c.Pointer(Bytef)
    avail_in: UInt
)
pub z_ok: i32 = 0
@libz.named("compressBound")
pub compress_bound: (source_len: ULong) -> ULong
```

| In C | Here |
|---|---|
| a function | the same, by its name in small letters. One that ends in `...` stands there without those values |
| a `typedef` | a second name. One of a function is written out where it is used |
| a `struct` | a record. One that cannot be laid out, or whose fields the header hides, is a type of its own that only goes behind a `c.Pointer` |
| an `enum` | a record with a number, and a constant for each member: C can give one that has no name |
| `#define` with a number, a string or an expression of these | a constant |
| `char`, `void *` | `u8`, `c.Pointer(u8)` |

- **What is not translated stands at the end, with its line and the reason**: macros with parameters, variables, `va_list`, `long double`, functions whose code is in the header.
- Only what the header itself says is printed, with the types of others that it needs. `--also easy.h` prints an included one too, and the end names those that have functions.
- The preprocessor is that of a C compiler, `cc` or `--cc PROGRAM`, and what follows the library goes to it, as in `-I include`. Without one, give the output of `cc -E -dD` as `FILE.i`. Building a program needs neither.
- The output is for the system where it was made. A type can differ elsewhere: `off_t` is a `long` on Linux and not on Windows.
- Where C may be given no function at all, declare it once more in a file of your own, with a `c.Pointer(u8)` in that place, and hand over `c.Pointer.null()`. The library is there for such lines: `@zlib.libz.named("inflateBack")`.
- `pub(package)` in the first line says who may use the file. Add the others: `pub(package, reader)`.
