# Ship a program

`snacc build` makes one file that needs nothing installed where it runs. Copy it there.

```sh
snacc build .                      # the executable, named after the directory
snacc build . --out dist/notes     # or where you say
```

A hello world is about 21 kB.

## For other systems
Any `snacc` builds for all of these, with no other tools:

```sh
snacc build . --target x86_64-linux      --out dist/notes-linux
snacc build . --target aarch64-linux     --out dist/notes-linux-arm
snacc build . --target x86_64-windows    --out dist/notes.exe
snacc build . --target aarch64-macos     --out dist/notes-mac
```

`x86_64-macos` is there too. `snacc check --target x86_64-windows .` finds what a system lacks before you build. A test can be for some systems only: [`@testing.Only`](../tools/testing.md#tests-for-some-systems).

| Where | Note |
|---|---|
| Linux | a static executable that runs on any distribution |
| Linux with [C](../library/system/c.md) | loaded by the system with its libraries. `--target x86_64-linux-musl` for Alpine |
| newer CPUs only | `--level v3` uses AVX2, and the program stops at start on a CPU without it |

## Before you release
```sh
snacc format --check .    # fails when a file is not formatted
snacc check --strict .    # also fails for notes
snacc test .
snacc build . --out dist/notes
```

Each of these exits with 1 on failure, so the lines work in CI as they are.

## A version number
A file of the program can be part of it: `version := use "version.txt"` is its text as a `str`. With [`std.cli`](../library/terminal/cli.md), `@cli.Version("1.2.0")` makes `--version` print it.

## Embedded files
`use "page.html"` puts a file into the program, and `use "assets/"` a whole directory: [embedding](../language/modules.md#embedding-files). The same sources give the same bytes on every machine.
