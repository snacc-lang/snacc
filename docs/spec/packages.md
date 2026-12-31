# Packages

A package is an *acorn*: a directory with an `acorn.sn`. That file is what others see, and nothing else is. Most of it are second names for what stands in the other files:

```parts
use json.reader
use json.writer

pub Token := reader.Token
pub write := writer.write
```

Whoever uses the package writes `use json`, and then `json.Token` and `json.write`. A block that adds functions to a type of others stands in `acorn.sn` itself, or it stays inside.

## The program names them all
The `acorn.sn` next to `main.sn` says which packages a program consists of, and where they stand:

```parts
use std.acorn

uses := [
    acorn.Dir("json", "../json")
    acorn.Dir("fast", "libs/fast", raw = True)
]
```

A package from somewhere else has a line that `snacc acorn add` writes, see [below](#from-an-address).

- **Every package stands there once**, those that others bring along too. So the length of the list says what a program depends on. When a package needs one that is not there, the refusal writes the line.
- The name is the one that all files use. A path is seen from the file that says it.
- The compiler reads this before anything runs, so names, paths and `raw` are written out.

A package has such a list as well, with those that its own files use. It decides which names mean a package in there, so nothing that a program names changes what a package means. Where such a package comes from is up to the program.

Packages cannot use each other in circles. A name cannot be a package and a file at once.

## Settings
The program's `acorn.sn` can say how it is built:

```parts
use std.acorn

build := acorn.Build(inline = 40, stack = 64 * 1024 * 1024)
```

| Setting | Default | |
|---|---|---|
| `inline` | 7 | the largest function that is inlined at every call, in syntax nodes. 0 inlines nothing |
| `stack` | 1G | bytes of stack for the program and for each thread |
| `eval.steps` | 300_000_000 | how many steps a value may take at compile time |
| `eval.memory` | 256M | how many bytes it may take |
| `debug.variables` | 0 | 1 lets a debugger show [parameters and locals](../commands.md#variables) of what `--debug` builds |

A value is an integer or a product of integers. For one build, `--set stack=64M` goes before `acorn.sn`, with K, M and G for 1024 and its powers. `snacc debug settings` lists all of them with where each comes from. What a dependency sets is ignored. `checks := acorn.Checks(..)` in the same file chooses what [`snacc check`](checks.md) says.

## Rights
A package has none of its own. What it can touch is what its functions take, so its signatures say all of it. Without any it can still run forever, panic or `exit` the program. `use "file"` reaches only what is in its directory.

The exception is `raw`, the way to the machine, which no signature shows. A package has it only when the program says `raw = True` for it, and then only in files that begin with `pub(...)`, which [others cannot use](modules.md). That counts for this package alone: one that it brings along needs a line that says so itself.

## From an address
```sh
snacc acorn add toml https://example.org/toml --at v1.2
```

This fetches the package with `git` and writes its line, and one for each package that it brings along. It prints the address of each:

```parts
acorn.Git("toml", "https://example.org/toml", rev = "4f2a...", hash = "9c01...")
```

- `rev` is the commit, since a tag or a branch can mean something else tomorrow. `--dir` is for a package that does not stand at the top there, and becomes `dir = "..."`.
- **`hash` decides.** It is the SHA-256 over every file: its path, its size and its bytes. Files with another hash are refused, and the right ones are right wherever they came from. Every build looks at that again, so nobody can change them in the store either.
- For a name that is there already, `add` puts the new version in the place of the old one. What a package brings along never does that: the line that the program has stays.
- `add` never writes `raw = True`. It says when a package asks for it. A line that has it keeps it only for the same files: after another version somebody looks and allows it again.
- Addresses are `https`, `http`, `ssh`, `git` or a path. Nothing else is asked, also not when the settings of `git` allow it, since a package that comes along brings an address that nobody here wrote.

`snacc acorn fetch` gets what the list names and this machine does not have, for somebody who just got the program. No other command uses the network, so a build is the same without one. Fetched packages stand in the *burrow*, `~/.cache/snacc/burrow`, or below `XDG_CACHE_HOME`, once for all programs.

## Working on one
`snacc check` and `snacc test` in the directory of a package start at its `acorn.sn`. Its tests are not part of a program that uses it.
