# Packages

A package is a directory with a `package.sn`. Use one to split a program into parts, or to use code from others. The `package.sn` is all that others see of it, and it mostly gives second names to what is in the other files:

```parts
use json.reader
use json.writer

pub Token := reader.Token
pub write := writer.write
```

Whoever uses the package writes `use json`, and then `json.Token` and `json.write`. A block that adds functions to a type of another package goes in `package.sn` itself, or it stays private.

## What a program lists

The `package.sn` next to `main.sn` lists the packages a program consists of:

```parts
use std.package

uses := [
    package.Git(
        "ann/toml"
        version = "1.2.0"
        url = "https://example.org/toml"
        rev = "4f2a..."
        hash = "sha256:9c01..."
        takes = ["fs.Reader"]
    )
    package.Dir("libs/shapes")
]
brings := [package.Dir("libs/lines")]
```

| List | Has |
|---|---|
| `uses` | what your files say `use` for |
| `brings` | what those need. `snacc package add` writes it |
| `tests` | what only your tests use. Outside of a `test` it is refused |

- **Every package is listed once**, in one of the three. So the length of the lists is what your program depends on. When a package needs one that is missing, the error writes the line for you.
- A package from others is `owner/name`, and files write only the last part: `use toml`. If two have the same last part, `called = "toml2"` gives one another word in your files. Packages deep inside may share a word without that.
- `package.Dir` is for what is not released. The path is relative to the file that states it. Its name is the one in its `about`, or the last part of the path.
- The compiler reads this before anything runs, so everything is written as literals. A list or a field with a name that nobody reads is a mistake.

A package has such lists too, and only its `uses` counts for others. They decide which words mean a package inside it, so nothing your program names changes what a package means. Where such a package comes from is up to the program. Packages cannot depend on each other in a cycle, and a word cannot be both a package and a file.

### Packages of your own

A directory of your program becomes a package with `snacc package add ./libs/shapes`. When it uses another one, it lists that too, with the path seen from itself:

```parts
use std.package
use dots

uses := [package.Dir("../dots")]
```

`add` then writes `package.Dir("libs/shapes")` into `uses` of the program and `package.Dir("libs/dots")` into `brings`.

A directory is taken as it is, also when it is a repository. To try a release before you push it, `add` it as `file:///path/to/it`, or with `--at`.

## Add a package

```sh
snacc package add https://example.org/toml
```

This fetches the newest release with `git`, writes its line and one for each package it brings along, and prints each URL.

| | |
|---|---|
| `--at 1.2.0` | this version, tag or commit. `URL@1.2.0` is the same. 7 or more hex digits are always a commit |
| `--dir cbor` | the package in this directory of the repository |
| `--called toml2` | what your files write behind `use` |
| `--tests`, `--uses` | goes into this list. Without them a line stays where it is |

With the name of a listed package instead of a URL, `add` changes its version, or puts one from `brings` into `uses`. `remove NAME` takes one out, with what nobody needs any more. All of these work in the directory of the program.

**A release is a tag**: `v1.2.0`, or `cbor/v1.2.0` for the package in the directory `cbor`. Nothing else is ever taken without `--at`. A commit that is no release gets a line that says so: `version = "1.2.0+4f2a9c01b2d3"`.

**`hash` decides.** It is the SHA-256 over every file of the package: path, size and bytes. Files with another hash are refused, and matching files are fine wherever they came from. Every build checks again, so nobody can change them in the cache either.

`snacc package fetch` downloads what the lists name and your machine lacks, for somebody who just got the program. No other command uses the network, so a build works without it. Packages are cached once for all programs in `~/.cache/snacc/packages`, or below `XDG_CACHE_HOME`. To clear that, delete the directory: `fetch` gets back what a program needs.

In CI, run `snacc package fetch` and then build. `fetch` never changes `package.sn` and takes only the files with the hashes there, so there is no lock file and no flag to freeze one. It ends with 1 when a package can be given more than its line [says](#rights). To keep the cache between runs, point `XDG_CACHE_HOME` at a directory and use `package.sn` as its key.
## Versions

A release that cannot be taken [is passed over](packages/changes.md#a-release-that-is-passed-over). From 1.0 on the first number says that something breaks, and below that the middle one. `add` and `update` take the newest version that does not break and that your snacc can read. `snacc package update --check` shows what there is. It ends with 1 when `update` would change something or an address does not answer, and else with 0:

| package | version | newest | breaks |
|---|---|---|---|
| `ann/toml` | 1.2.0 | 1.3.0 | 2.0.0 |

There is one version of each package in a program. `add` stops when two packages need versions that break each other, and says who needs which. With `--at` you decide: it goes on, and the line that is there stays. [When packages change](packages/changes.md) shows what to do then, and when files are not what they were.

## Whom you trust

**The name is what a package claims, and the URL is who you trust.**

- When a name that you have comes from another URL, `add` stops and shows both. `--at` puts the new one in, for the packages deep inside too, which is how you use a fork.
- A line that you added is never replaced by one that a package brings along.
- Packages that others bring come by `https` only, and only as a release. You can also add by `ssh` or from a path. Mirrors work through the setting `url.<base>.insteadOf` of `git`.
- The owners `snacc` and `snacc-lang` are only accepted from `https://github.com/snacc-lang/`.
- A release stays what it was. When its tag is at another commit now or gone, `add` and `update` say so and keep your files.
- A package holds plain files with names that every system can have. Links, submodules, more than 10000 files and directories and more than 64 MB are refused before a file of it is written.
- The download has a limit of its own, since `git` gets the whole repository and not only your package: 128 MB. A server that says nothing for 120 seconds is given up, or after the seconds of `http.lowSpeedTime` in your settings of `git`.
- A URL has only letters, digits and `-._~:/@%+`, and no password. When the package at a URL calls itself something else, `update` stops.
- `git` never obeys the settings of the directory you stand in, only yours.
- `add` never writes `raw = True`, but says when a package uses it. An existing `raw` stays only for the same files.

## Rights

A package has no rights of its own. It can only touch what its functions take, and `snacc package tree` lists that in `takes`: `fs.Reader` for one that reads files, `System` for one that can do everything. A function that you pass, or a type of yours, does what you wrote it to. Even then it can run forever, panic or `exit` the program. `use "file"` only reaches files in the package directory. **No release gets more by itself**: `add` writes what a package can be given into its line, as `takes = ["fs.Reader"]`, and [`update` passes over a release that takes more](packages/changes.md#a-release-that-takes-more) until you change that line. So it is in the diff that others read.

**The exception is `raw`**, access to the machine, which no signature shows. A package has it only when the program says `raw = True`, and only in files that begin with `pub(...)`, which [others cannot use](../language/modules.md). Others name its `raw` nowhere, but whoever calls its functions can do what these do. So a package without `raw` that uses one with it is listed as `raw by NAME`. One it brings along needs its own line that says so. `snacc check` warns about a `raw = True` that no file needs.

## Release a package

`snacc package new shapes --owner ann` makes the package `ann/shapes` in the directory `shapes`. Without `--owner` it makes a program. A package says what it is:

```parts
use std.package

about := package.About("ann/shapes", version = "0.1.0", snacc = "0.1", license = "MIT")
```

`snacc` is the version it was made with. `check` raises an old one. An older compiler that cannot read something in the package says that first. The first comment of the file is what `snacc doc` shows. `about` stands alone at the start of a line, since it is read before the rest.

1. Set `version`, write a file `LICENSE`, and commit.
2. `snacc package check` runs what `snacc check` and `snacc test` run, and says what is missing.
3. `git tag v0.1.0`, and push the tag.

In a package directory, `snacc check` and `snacc test` start at its `package.sn`. If it uses `raw`, only `snacc package check` runs its tests, since they can do anything on your machine. Its tests are not part of a program that uses it. `snacc doc shapes` shows a package that your program lists.

## Settings

The program's `package.sn` can say how it is built. What a dependency says there is ignored.

```parts
use std.package

build := package.Build(inline = 40, stack = 64 * 1024 * 1024)
```

| Setting | Default | |
|---|---|---|
| `inline` | 7 | largest function inlined at every call, in syntax nodes. 0 inlines nothing |
| `small` | none | modules, each with all below it, in which no call is inlined: for code that seldom runs |
| `stack` | 1G | bytes of stack for the program and each thread |
| `align` | 0 | bytes that a short loop does not cross where that costs time. 0 follows the machine (64 on x86_64, none on ARM), 1 turns it off |
| `eval.steps` | 300_000_000 | how many steps a value may take at compile time |
| `eval.memory` | 256M | how many bytes it may take |
| `debug.variables` | 0 | 1 lets a debugger show [parameters and locals](debugging.md#gdb-and-lldb) with `--debug` |
| `bare` | 2M, 4M | stack and heap of a program [without an operating system](../guide/bare.md#memory) |

- A value is an integer or a product of integers, and `small` is a list: `small = ["commands", "std.html"]`. `--set stack=64M` overrides it for one build, with K, M and G as powers of 1024.
- `snacc package settings` lists them, all but `small`, with where each comes from.
- `checks := package.Checks(..)` in the same file configures [`snacc check`](checks.md).
