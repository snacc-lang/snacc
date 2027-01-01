# Bindings for a C header

`snacc util bindings` turns a C header into declarations for [`std.c`](../library/system/c.md). Run it once and keep the output with your sources:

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

| In C | In snacc |
|---|---|
| a function | a function, named in lower case. One that ends in `...` is declared without those values |
| a `typedef` | a second name. A function typedef is written out where it is used |
| a `struct` | a record, with `@c.Packed`, `@c.Align`, `@c.Bits` and arrays where C has them. One that cannot be laid out, or whose fields the header hides, is its own type, only used behind a `c.Pointer` |
| a `union` | a type with `@c.Union`. Where no member covers all of it, a variant `Bytes` of an array stands in front |
| a variable | a function with `@c.Variable`, which gives its address |
| an `enum` | a record with a number, and a constant for each member, since C can give a value that has no name |
| `#define` of a number, string or expression of these | a constant |
| `char`, `void *` | `u8`, `c.Pointer(u8)` |

- **What is not translated is listed at the end, with line and reason**: macros with parameters, `va_list`, `long double`, 128-bit numbers, vectors, functions with code in the header.
- Only what the header itself declares is printed, plus the types it needs. `--also easy.h` prints an included header too, and the end of the output names those that have functions.
- It uses the preprocessor of a C compiler, `cc` or `--cc PROGRAM`, and passes on what follows the library, such as `-I include`, so options of `snacc` stand before the header. Without a compiler, pass the output of `cc -E -dD` as `FILE.i`. Building your program needs neither.
- The output is for the system it was made on. A type can differ elsewhere: `off_t` is a `long` on Linux but not on Windows.
- Where C may be given no function at all, declare that function again in your own file with a `c.Pointer(u8)` in that place, and pass `c.Pointer.null()`. The library value is there for such lines: `@zlib.libz.named("inflateBack")`.
- `pub(package)` in the first line says who may use the file. Add other users: `pub(package, reader)`.
