# Ship a program

`snacc build` makes one file that needs nothing installed where it runs. Copy it there.

```sh
snacc build .              # the executable, named after the directory
snacc build . --out notes  # or where you say
```

A hello world is about 20 kB.

## For other systems
Any `snacc` builds for all of these, with no other tools:

```sh
snacc build . --target x86_64-linux      --out notes-linux
snacc build . --target aarch64-linux     --out notes-linux-arm
snacc build . --target x86_64-windows    --out notes.exe
snacc build . --target aarch64-macos     --out notes-mac
```

`x86_64-macos` is there too, and so are [WebAssembly](../tools/wasm.md) (`wasm32-wasi`) and [bare machines](bare.md). `snacc check --target x86_64-windows .` checks for that system without building; what it cannot do is an `io.Unsupported` when the program runs. A test can be for some systems only: [`@testing.Only`](../tools/testing.md#tests-for-some-systems).

| Where | Note |
|---|---|
| Linux | a static executable that runs on any distribution, from Linux 5.3 on. Before 5.11, and in a container that forbids `close_range`, to start a program needs `/proc`, and is `io.Unsupported` without it |
| Linux with [C](../library/system/c.md) | loaded by the system with its libraries. `--target x86_64-linux-musl` for Alpine |
| newer CPUs only | `--level v3` uses AVX2, and the program stops at start on a CPU without it |

## Before you release
```sh
snacc format --check .  # fails when a file is not formatted
snacc check --strict .  # also fails on notes, the mildest findings
snacc test .
snacc build . --out notes
```

Each of these exits with 1 on failure, so the lines work in CI as they are.

## Files inside the program
`use "page.html"` puts a file into the program as a `str`, and `use "assets/"` a whole directory: [embedding](../language/modules.md#embedding-files). The same sources give the same bytes on every machine.

For a version number, `version := use "version.txt"` reads one from a file, or `@cli.Version("1.2.0")` of [`std.cli`](../library/terminal/cli.md) makes `--version` print it.
