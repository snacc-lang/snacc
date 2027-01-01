# Modules

A program is split into files, and each file is a module named after its path. Here is how files use each other and what they show.

`use json.reader` makes the file `json/reader.sn` available as `reader`:

```parts
use json.reader

first := (source: str) -> Option(reader.Token) { reader.next_token(source, 0) }
```

## `use`
Brackets hold several modules whose paths start the same. They are separated like any other list and can be nested. A last part with a capital is a type of the module. It brings its variants, so you can use it here without the module in front.

```parts
use std.(
    fs
    maps.(Map, Set)
    strings
)
```

Functions and values keep their module in front, as in `strings.join`. What a file uses isn't visible through it: a file that wants `Map` too has to say so. Files can use each other in circles.

Two modules with the same name, or a module that would hide something else, need another name for one of them. That name is for this file alone:

```parts
old := use archive.reader
```

## Visibility
A definition is visible in its own file only. The same goes for each method of a type.

| Written | Visible to |
|---|---|
| nothing | the file |
| `pub` | every file of the package |
| `pub(parser, check.facts)` | these modules and all below them |
| `pub(raw)` | [files that may use `raw`](../library/system/c.md#who-may) |

```parts
pub parse := (text: &str) -> Shape { build(tokens(text)) }
pub(parser, check.facts) build := (all: List(Token)) -> Shape { Shape(all.len()) }
tokens := (text: &str) -> List(Token) { [] }
```

The names in the brackets are modules of the same package: files or directories of it, also ones that the file is inside of. `raw` can be listed too.

`pub(json)` alone on the first line is about the whole file: only `json` and what is below it can use the module.

What other packages see is decided by `package.sn`: [packages](../tools/packages.md).

### Variants and fields
A variant is as visible as its type: a file that can't name the type can neither make its variants nor match on them, and `_` is all that fits such a value there. With `pub Shape := shapes.Shape`, the second name brings the variants to whoever sees that name.

A field is as visible as its type. `priv` in front of one keeps it for the file, and in front of the brackets it does that for all of them. Only that file can make a value of such a type. A pattern in another file can still skip the field with `_`.

```parts
pub Reader := (path: str, priv at: int = 0)
pub File := priv (handle: int, path: str)
```

### `==`, `hash`, `<` and `str`
These are called wherever a value of the type goes, also inside another value. So they must be as visible as the type, and one that is less visible is refused:

```parts
pub Point := (x: int) { pub str := (&self) -> str { "{self.x}" } }
```

## Second names
`name := module.name` in a file gives a second name to what is there. It is the same thing: a function keeps its type parameters and defaults, and a type brings its variants.

```parts
use shapes

Shape := shapes.Shape
area := shapes.area
```

## Embedding files
`use` with a string is a value: the content of that file, as a `str`. It is read when the program is built.

```parts
help := use "help.txt"
```

A path that ends in `/` is a directory. Its value is a list of every file in it and below, sorted by path, with paths relative to the directory.

```parts
pages: List((path: str, text: str)) = use "pages/"
```

- The path is relative to the file that says it.
- `..` leads out of its directory, but never out of the directory of the program, not even through a link.
- No `{ }` in the embedded file is run as code, and its bytes stay as they are.

## The standard library
| Part | Needs | Holds |
|---|---|---|
| `core` | memory and a system | what every file can see, see [core](../library/core.md) |
| `std` | nothing | what anybody could have written, see [std](../library/README.md) |

Both come with the compiler. `use std.strings` brings in one file of `std`, and only what you use goes into the program. You need no `use core` for its names. In a file that has its own `exit`, `use core` lets you write `core.exit` for the one of the library.

**You can't replace `core` or `std`.** `std` is always the library, so a file of the program at `std/strings.sn` is never looked at. A program has no `core.sn` and no directory `core` that it could use, and no package is called `core` or `std`.

To change the library, write out a copy with `snacc util library DIR` and build with `snacc build --library DIR`. The copy holds a `core.sn`, a `core`, a `std` and a `bare`.

A file of `std` that uses `raw`, the way to the machine, begins with a line such as `pub(std)`, so no program can use it. Everything else in `std` is ordinary snacc.

## Conventions
- Names are whole words. The path gives the context, so `reader.Token`, not `reader.JsonToken`.
- A function that makes a value of its type is `new`, or `from` when it converts. Where a type has several of those, each says from what: `from_der`, `from_pem`.
- A [test](../tools/testing.md) stands in the same file as what it tests.
- [`snacc format`](../tools/format.md) lays out every file.
- [`snacc check`](../tools/checks.md) needs no `main`, so it works on a library too. In a package without a `main.sn` it takes every file below, except packages and programs inside it. A copy of the library is checked whole. Without either, name the files: `snacc check *.sn` takes each as a program of its own. It also reports what is unused in a correct program.
