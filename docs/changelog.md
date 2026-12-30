# Changelog

## 0.1.0, not released yet
The first version.

- One executable of about 4 MB with the compiler, the library, the formatter, the test runner, the package commands and the language server in it. It compiles itself from its own sources.
- Runs on and writes programs for `x86_64-linux` and `aarch64-linux`. `x86_64-windows` works under wine, `x86_64-macos` and `aarch64-macos` under Darling. CI runs the whole suite on real macOS and Windows.
- The language is in [spec](spec/README.md), and the [tour](tour.md) is the short way in.
- `std.compress` for gzip, zlib, deflate and Zstandard, and `std.hash` with CRC-32, Adler-32, XXH64 and XXH3: [encoding](spec/encoding.md).
- `use std.(fs, maps.Map)` takes several modules, `old := use other.reader` gives one another name, and a type can be used alone: [modules](spec/modules.md).
- `sys.signals` waits for signals: [process](spec/process.md).
- `std.crypto`: SHA-2, SHA-3, SHAKE, HMAC, HKDF, ChaCha20-Poly1305, XChaCha20-Poly1305, X25519, Ed25519, ML-KEM, X-Wing, ML-DSA and SLH-DSA: [crypto](spec/crypto.md).
- Functions of C libraries can be called on macOS and Windows: [C](decisions/c.md).
- A shift of lanes by a known number is one instruction.
- `snacc format` keeps lines at 100 characters, or what `package.sn` says: [format](spec/format.md).
- Editors get errors, completion, renames and hovers from `snacc lsp`: [editors](editors.md).
- The license is the Boost Software License 1.0, which asks nothing of compiled programs.

Known gaps:
- A program for Linux cannot call C yet: [C](decisions/c.md).
- A `.0` version: programs that work today may need changes for the next one. Pin the version you use.
