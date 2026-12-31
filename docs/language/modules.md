# Modules and conventions

## Files
A file is a module named after its path. `use json.reader` makes it available as `reader`:

```parts
use json.reader

first := (source: str) -> Option(reader.Token) { reader.next_token(source, 0) }
```

Brackets hold several that have the beginning of the path in common, separated like any other list, and can stand in each other. A last part with a capital is a type of the module and brings its variants, so it needs nothing in front of it here.

```parts
use std.(
    fs
    maps.(Map, Set)
    strings
)
```

Two modules of one name need another name for one of them, and so does one that would hide something else. It is for this file alone.

```parts
old := use archive.reader
```

What a file uses is not visible through it: whoever wants `Map` too says so. Functions and values keep their module in front, `strings.join`.

Files may use each other in circles.

## Who sees what
A definition is for its own file. `pub` in front of it shows it to every file of the package, and with names behind it only to these modules and all below them. The same goes for each method of a type. [`pub(raw)`](../library/system/c.md#who-may) shows it to files that may use `raw`.

```parts
pub parse := (text: &str) -> Shape { build(tokens(text)) }
pub(parser, check.facts) build := (all: List(Token)) -> Shape { Shape(all.len()) }
tokens := (text: &str) -> List(Token) { [] }
```

A field is as visible as its type. `priv` in front of one keeps it for the file, and in front of the brackets all of them. Only that file makes a value of such a type. A pattern of another file can still pass over the field with `_`.

```parts
pub Reader := (path: str, priv at: int = 0)
pub File := priv (handle: int, path: str)
```

`pub(json)` alone on the first line is about the whole file: only `json` and what is below it can use the module. What other packages see is said by `package.sn`: [packages](../tools/packages.md).

Those names are modules of the same package, directories of them or ones that the file stands in, and `raw`.

`==`, `hash`, `<` and `str` of a type are asked wherever a value of it goes, also inside of another one. So they are seen wherever the type is, and one with less is refused:

```parts
pub Point := (x: int) { pub str := (&self) -> str { "{self.x}" } }
```

## Second names

`name := module.name` in a file is a second name for what stands there. It is the same thing: a function keeps its type parameters and its defaults, and a type brings its variants along.

```parts
use shapes

Shape := shapes.Shape
area := shapes.area
```

## Other files
`use` with a string is a value: what stands in that file, as a `str`. It is read when the program is built and stands in it, so nothing is looked for when the program runs.

```parts
help := use "help.txt"
```

A path that ends in `/` is a directory. Its value is a list with every file in it and below, in the order of their paths, which are seen from there.

```parts
pages: List((path: str, text: str)) = use "pages/"
```

The path starts at the file that says it. `..` leads out of its directory, and never out of the directory of the program, not by a link either. No `{ }` in the file is code, and its bytes stay as they are.

## Packages
See [packages](../tools/packages.md): a directory with a `package.sn`, which says what others see and which other packages it uses.

## Conventions
- `snacc format` lays out every file: [format](../tools/format.md).
- `snacc check` needs no `main`, so it goes through a library too: in a package without a `main.sn` it takes every file below, but for a package or a program that stands inside.
- It also says what is [unused](../tools/checks.md) in a program that is right.
- Names are whole words. The path gives the context, so `reader.Token`, not `reader.JsonToken`.
- A function that makes a value of its type is `new`, or `from_...` when it converts.
- A [test](../tools/testing.md) stands in the same file.

## The library
| Part | Needs | Holds |
|---|---|---|
| `core` | memory and a system | what every file can see, see [library](../library/core.md) |
| `std` | nothing | what anybody could have written, see [std](../library/README.md) |

Both come with the compiler. `use std.strings` brings one file of `std`, and only what is used goes into the program. `std` is always the library: a file of the program at `std/strings.sn` is never looked at, so nothing can take the place of what other files trust. The same goes for `core`: a program has no `core.sn` and no directory `core` that it could use, and no package is called `core` or `std`. Nobody needs `use core` for what it holds, but where a file has a name of its own for something, `core.exit` still is the one of the library. To change the library, write it out and name the copy: `snacc util library DIR`, then `snacc build --library DIR`, with a `core.sn`, a `core` and a `std` in it.

A file of `std` that has `raw`, the way to the machine, begins with a line such as `pub(std)`, so no program can use it. Everything else in `std` is ordinary snacc.
