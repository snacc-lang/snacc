# Packages

A package is a directory with a `package.sn`. Use one to split a program into parts, or to use code from others. The `package.sn` is all that others see of it, and it mostly gives second names to what is in the other files:

```parts
use json.reader
use json.writer

pub Token := reader.Token
pub write := writer.write
```

Whoever uses the package writes `use json`, and then `json.Token` and `json.write`. A block that adds functions to a type of another package goes in `package.sn` itself, or it stays private.

## The program lists every package

The `package.sn` next to `main.sn` lists the packages a program consists of, and where they are:

```parts
use std.package

uses := [
    package.Dir("json", "../json")
    package.Dir("fast", "libs/fast", raw = True)
]
```

A package from elsewhere gets a line that [`snacc package add`](#add-a-package-from-a-url) writes.

- **Every package is listed once**, including those that others bring along. So the length of the list is what your program depends on. When a package needs one that is missing, the error writes the line for you.
- The name is the one all files use. A path is relative to the file that states it.
- The compiler reads this before anything runs, so names, paths and `raw` are written as literals.

A package has such a list too, with what its own files use. It decides which names mean a package inside it, so nothing your program names changes what a package means. Where such a package comes from is up to the program. Packages cannot depend on each other in a cycle, and a name cannot be both a package and a file.

## Add a package from a URL

```sh
snacc package add toml https://example.org/toml --at v1.2
```

This fetches the package with `git`, writes its line and one for each package it brings along, and prints each URL:

```parts
package.Git("toml", "https://example.org/toml", rev = "4f2a...", hash = "9c01...")
```

- `rev` is the commit, since a tag or branch can point elsewhere tomorrow. `--dir` is for a package that is not at the top of the repository, and becomes `dir = "..."`.
- **`hash` decides.** It is the SHA-256 over every file: path, size and bytes. Files with another hash are refused, and matching files are fine wherever they came from. Every build checks again, so nobody can change them in the cache either.
- `add` with an existing name replaces the version. A package that brings others along never does that: the program's line stays.
- `add` never writes `raw = True`, but says when a package asks for it. An existing `raw` stays only for the same files. After another version, look at it and allow it again.
- URLs are `https`, `http`, `ssh`, `git` or a path. Nothing else is fetched, even if your `git` settings allow it, since a package brings URLs that nobody here wrote.

`snacc package fetch` downloads what the list names and your machine lacks, for somebody who just got the program. No other command uses the network, so a build works without it. Packages are cached once for all programs in `~/.cache/snacc/packages`, or below `XDG_CACHE_HOME`.

## Rights

A package has no rights of its own. It can only touch what its functions take, so the signatures say it all. Even then it can run forever, panic or `exit` the program. `use "file"` only reaches files in the package directory.

**The exception is `raw`**, access to the machine, which no signature shows. A package has it only when the program says `raw = True`, and only in files that begin with `pub(...)`, which [others cannot use](../language/modules.md). This applies to that package alone: one it brings along needs its own line that says so.

## Settings

The program's `package.sn` can say how it is built:

```parts
use std.package

build := package.Build(inline = 40, stack = 64 * 1024 * 1024)
```

| Setting | Default | |
|---|---|---|
| `inline` | 7 | largest function inlined at every call, in syntax nodes. 0 inlines nothing |
| `stack` | 1G | bytes of stack for the program and each thread |
| `align` | 0 | bytes that a short loop does not cross where that costs time. 0 follows the machine (64 on x86_64, none on ARM), 1 turns it off |
| `eval.steps` | 300_000_000 | how many steps a value may take at compile time |
| `eval.memory` | 256M | how many bytes it may take |
| `debug.variables` | 0 | 1 lets a debugger show [parameters and locals](commands.md#variables) with `--debug` |

- A value is an integer or a product of integers.
- For one build, `--set stack=64M` overrides `package.sn`, with K, M and G as powers of 1024.
- `snacc package settings` lists them all with where each comes from.
- Settings of a dependency are ignored.
- `checks := package.Checks(..)` in the same file configures [`snacc check`](checks.md).

## Working on a package

In a package directory, `snacc check` and `snacc test` start at its `package.sn`. Its tests are not part of a program that uses it.
