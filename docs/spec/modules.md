# Modules and conventions

## Files
A file is a module named after its path. `use json.reader` makes it available as `reader`:

```parts
use json.reader

first = (source: Text) -> Option(reader.Token) { reader.next_token(source, 0) }
```

Everything in a file is visible to other files of its package, except names starting with `_`. That goes for parts and functions of a type as well: one with a private part is made, and gives that part, only in its own file. A pattern of another file can still pass over it with `_`. Files may use each other in circles.

## Other files
`use` with a text is a value: what stands in that file, as a `Text`. It is read when the program is built and stands in it, so nothing is looked for when the program runs.

```parts
help = use "help.txt"
```

The path starts at the file that says it. `..` leads out of its folder, and never out of the folder of the program. No `{ }` in the file is a part, and its bytes stay as they are.

## Packages
A package is a folder with a `package.sn`. That file is what others see, and nothing else is:

```parts
use json.reader
use json.writer

Token = reader.Token
write = writer.write
```

A package names the packages it uses, each pinned by the hash of its content. Building runs no code from a package. Packages cannot use each other in circles.

## Conventions
- `snacc format` has one layout and no options: 4 spaces, one item per line once a line is longer than 100.
- Lints are on by default. A project can turn one off, with a reason, or add its own.
- Names are whole words. The path gives the context, so `reader.Token`, not `reader.JsonToken`.
- A function that makes a value of its type is `new`, or `from_...` when it converts.
- A [test](testing.md) stands in the same file.

## The library
| Part | Needs | Holds |
|---|---|---|
| `core` | nothing | numbers, `Bool`, `Option`, `Result`, `Text`, references, `bits` |
| `core.heap` | memory | `List`, `any`, `Shared` |
| `std` | a system | `map`, `set`, `text`, `math`, `random`, `time`, `file`, `net`, `process` |

`core` and `core.heap` are specified in [library](library.md). `std` is ordinary snacc and has no privileges your code lacks. It is not specified yet.
