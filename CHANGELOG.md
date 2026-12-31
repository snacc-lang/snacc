# Changelog

## 0.1.0-alpha.1, not released yet
The first version. It is an alpha: a program that works today may need changes for the next one, so note the version you use.

### Language
- Values with one owner, `&` and `&mut` without lifetimes in signatures, and a borrow that ends where it is last needed. A value that borrows from itself stays where it is: [references](docs/language/references.md).
- `Option`, `Result` and `?`, and a panic for an overflow, a bad index and other mistakes: [errors](docs/language/errors.md).
- Records, variants, and matches that have to cover every case, with ranges and `..` in patterns: [types](docs/language/types.md), [control](docs/language/control.md).
- Generic functions and types with bounds, also over numbers, with sums such as `Array(int, w * h)`: [generics](docs/language/generics.md).
- `@` runs ordinary code while compiling, and reflection goes through the fields of a type: [compile](docs/language/compile.md), [reflection](docs/language/reflection.md).
- Only `main` gets the outside world, and passes parts of it on: [system](docs/language/system.md).
- Definitions are private to their file. `pub` shows them, and `pub(parser)` shows them to one module: [modules](docs/language/modules.md).
- `Simd(T, n)` for many numbers at once, and functions that are compiled for each level of the CPU: [lanes](docs/language/lanes.md).

### Commands
- One executable with the compiler, the library and all tools. It compiles itself from its own sources.
- `run`, `build`, `test`, `check`, `format`, `repl`, `eval`, `explain` and `doc`, and `--watch` for some of them, which checks only what changed: [commands](docs/tools/commands.md).
- `package` creates and checks packages, and adds and updates those of others by address, version and hash. A release is a tag, and what breaks is never taken by itself: [packages](docs/tools/packages.md).
- A refusal of what other languages write, or of a name spelled almost right, says what to write instead. A command line that lacks something is shown its usage, or the commands to choose from.
- `check` finds more than errors, in seven layers with a level each, takes checks of your own, and writes most fixes with `--fix`: [checks](docs/tools/checks.md).
- `test` has coverage, filters, shards, repeats, expected texts in files that `--accept` writes, tests for some systems, and reports as JSON and JUnit. A failure says where two large values differ, and which round of a loop it is: [testing](docs/tools/testing.md).
- `test --fuzz TIME` searches for values that a `testing.counterexample` does not hold for, guided by which code they reach: [fuzzing](docs/tools/fuzzing.md).
- A generic function whose machine code is the same for two types stands once in the program.
- `profile` shows time, memory and size, with flame graphs and a timeline. `bench` compares with the last run: [bench](docs/tools/bench.md).
- `build --debug` for `gdb`, `lldb` and `perf`, which find the sources from any directory: [debugging](docs/tools/debugging.md). `--guard` finds memory that `raw` or C uses wrongly: [raw](docs/language/raw.md#--guard).
- `lsp` gives editors errors, completion (also of fields in a call and of keywords), renames, hovers and fixes, and keeps colors and outline while you type. After a change it checks only the bodies that changed, except on Windows: [editors](docs/tools/editors.md).
- `util bindings` writes the declarations of a C header: [bindings](docs/tools/bindings.md).
- `doc --html` makes a website of a package or the library, with a search. `doc --all --json` lists every name with its kind, file and line, to make your own.

### Library
[The library](docs/library/README.md) lists every module. In short:
- **Text**: strings, Unicode, regular expressions in linear time, HTML, Markdown.
- **Data**: JSON, TOML, CSV, `.env`, binary with integers of 1 to 8 bytes, hex, Base32, Base64 and UTF-16, and what a format of your own needs. Gzip, zlib, deflate and Zstandard, whole or in pieces, tar and zip, checksums, UUIDs, versions.
- **Collections**: maps and sets that keep their order, ordered maps, heaps, queues, bit sets, LRU caches, sorting.
- **Numbers**: floats with the same bits everywhere, integers and decimals of any size, statistics.
- **Files and processes**: directories that nothing leads out of, atomic writes, locks, watching, globs, other programs, copies of the running one, signals.
- **Terminal**: command lines read into a type, with completion for shells, prompts, progress bars, tables, colors, logs.
- **Concurrency**: `std.parallel` for all cores, `sys.tasks` for work that waits, with queues, pools and shared values.
- **Network**: TCP, UDP and Unix sockets, HTTP/1.1, HTTP/2 and [HTTP/3](docs/library/network/http3.md) with routes, forms, cookies and WebSocket, TLS 1.3, and QUIC, which is not settled.
- **Cryptography**: SHA-2, SHA-3, BLAKE2b, BLAKE3, HMAC, HKDF, Argon2id, ChaCha20-Poly1305, AES-GCM and AES-GCM-SIV, X25519, Ed25519, their relatives on the curves of NIST and 448, RSA, ML-KEM, X-Wing, ML-DSA, SLH-DSA, HPKE. Nobody outside of the project has audited it.
- **C**: functions, callbacks and records of C libraries: [C](docs/library/system/c.md).

### Packages
- [`lsp`](packages/lsp/README.md) is for writing a language server: framing, messages, positions in UTF-8, 16 and 32, `file:` URIs and the records of LSP 3.17. `snacc lsp` is built on it.
- [`object`](packages/object/README.md) writes executable files for Linux, Windows and macOS from machine code, as the compiler does: ELF, PE and Mach-O with its signature.

### Systems
- The compiler runs on Linux, Windows and macOS, on x86-64, and on 64-bit ARM for Linux and macOS. It makes programs for all of them from any of them.
- Editor files for VS Code, Neovim, Helix, Zed and what reads TextMate or Chroma grammars.
- `examples/` has eight small programs of one file, and four large ones: a search tool, a file server, a viewer for what fills a disk, and most of `jq`.

### Known gaps
- An Intel Mac was never tried. The suite for it runs with Rosetta.
