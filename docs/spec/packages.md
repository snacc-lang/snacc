# Packages

A package is a directory with a `package.sn`. That file is what others see, and nothing else is. Most of it are second names for what stands in the other files:

```parts
use json.reader
use json.writer

Token := reader.Token
write := writer.write
```

Whoever uses the package writes `use json`, and then `json.Token` and `json.write`. A block that adds functions to a type of others stands in `package.sn` itself, or it stays inside.

## The program names them all
The `package.sn` next to `main.sn` says which packages a program consists of, and where they stand:

```parts
use std.package

uses := [
    package.Dir("json", "../json")
    package.Dir("fast", "libs/fast", raw = True)
]
```

- **Every package stands there once**, those that others bring along too. So the length of the list says what a program depends on. When a package needs one that is not there, the refusal writes the line.
- The name is the one that all files use. A path is seen from the file that says it.
- The compiler reads this before anything runs, so names, paths and `raw` are written out.

A package has such a list as well, with those that its own files use. It decides which names mean a package in there, so nothing that a program names changes what a package means. Where such a package comes from is up to the program.

Packages cannot use each other in circles. A name cannot be a package and a file at once.

## Rights
A package has none of its own. What it can touch is what its functions take, so its signatures say all of it. `use "file"` reaches only what is in its directory.

The exception is `raw`, the way to the machine, which no signature shows. A package has it only when the program says `raw = True` for it, and then only in files that start with `_`. That counts for this package alone: one that it brings along needs a line that says so itself.

## Working on one
`snacc check` and `snacc test` in the directory of a package start at its `package.sn`. Its tests are not part of a program that uses it.
