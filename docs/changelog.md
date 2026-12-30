# Changelog

## 0.1.0-alpha.1, not released yet
The first version.

- One executable of about 4.9 MB with the compiler, the library, the formatter, the test runner, the package commands and the language server in it. It compiles itself from its own sources.
- Runs on and writes programs for `x86_64-linux` and `aarch64-linux`. `x86_64-windows` and `aarch64-macos` pass the suite on real machines in CI, `x86_64-macos` in Darling.
- The language is in [spec](spec/README.md), and the [tour](tour.md) is the short way in.
- `std.compress` for gzip, zlib, deflate and Zstandard, with dictionaries and `compress.Packer` for many small texts, and `std.hash` with CRC-32, Adler-32, XXH64 and XXH3: [encoding](spec/encoding.md).
- JSON, hex, Base64 and binary stand together in `std.encoding`. `std.encoding.binary` reads and writes integers in bytes, in either order.
- `use std.(fs, maps.Map)` takes several modules, `old := use other.reader` gives one another name, and a type can be used alone: [modules](spec/modules.md).
- `sys.signals` waits for signals: [process](spec/process.md).
- `std.crypto`: SHA-2, SHA-3, SHAKE, BLAKE2b, BLAKE3, HMAC, HKDF, Argon2id, ChaCha20-Poly1305, XChaCha20-Poly1305, AES-GCM, AES-GCM-SIV, X25519, Ed25519, ECDH and ECDSA on P-256, P-384, P-521 and secp256k1, BIP 340, ristretto255, ML-KEM, X-Wing, ML-DSA and SLH-DSA: [hashes](spec/hashes.md) and [crypto](spec/crypto.md). `std.crypto.tls` is TLS 1.3 for clients and servers: [tls](spec/tls.md). Nobody outside has audited any of it.
- `print` ends the line itself. `print(text, end = "")` does not.
- Every error, panic and check has a code that goes from the subject to the problem, as in `call.argument.missing`, and `snacc explain CODE` shows a program that gives it: [refusals](spec/refusals.md).
- What the commands print is one design: errors as a frame with the source in color and places that can be clicked, tables as wide as the terminal, sizes and times with three digits, one line for what was done, and `-q` for results and problems only. `std.layout` has the tables for every program: [terminal](spec/terminal.md).
- A function that a file adds to a type counts for interfaces, and the items of a list can differ where an `any` is wanted: [interfaces](spec/interfaces.md).
- `snacc build --debug` writes what `gdb`, `lldb` and `perf` need to show lines, names and the way back to `main`, and `snacc debug assembly` shows machine code beside its source: [commands](commands.md).
- `snacc debug size --why NAME` says who needs a function and what would go with it.
- `snacc doc --html DIR` writes the documentation of the library or a package as a website, and `--guide FILE` adds your own pages of Markdown.
- `std.html` makes pages out of values: [html](spec/html.md).
- `std.markdown` reads CommonMark 0.31.2 with the tables and strikethrough of GitHub: [markdown](spec/markdown.md).
- `std.bench` measures functions and compares with an earlier run: [bench](spec/bench.md).
- `testing.counterexample` tries a function with values by chance and gives the simplest one for which it fails: [tests](spec/testing.md).
- `snacc util info` and `snacc package update --check`.
- `snacc eval '6 * 7'` prints the value of an expression.
- `snacc test` repeats tests, lists them, shows the slowest and writes JSON or a JUnit report.
- `--watch` runs `run`, `check` or `test` again when a file changes, and `fs.Dir.watch` waits for one in a program: [commands](commands.md).
- A match that is not complete names the arms that are missing, and `check --fix` writes them. A name that is only spelled almost so is offered and never written: `guess` in the JSON of a refusal.
- `snacc check` finds much more than errors: 75 checks in seven layers, each with a level that `package.sn` chooses, and most with a fix: [checks](spec/checks.md).
- `std.log` writes log lines with fields, `std.urls` takes URLs apart, and `std.terminal` reads keys and draws on the whole screen.
- `std.c` calls functions of C libraries: [C](spec/c.md).
- A shift of lanes by a known number is one instruction.
- `snacc format` keeps lines at 100 characters, or what `package.sn` says: [format](spec/format.md).
- Editors get errors, completion, renames and hovers from `snacc lsp`: [editors](editors.md).
- The license is the Boost Software License 1.0, which asks nothing of compiled programs.

Known gaps:
- A `.0` version: programs that work today may need changes for the next one. Pin the version you use.
