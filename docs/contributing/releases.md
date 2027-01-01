# Releases

What a release consists of, and how it is known to work. What goes into which version is in the [roadmap](roadmap.md).

## Systems
| Target | Program | Asks the system through | The suite runs on |
|---|---|---|---|
| `x86_64-linux` | ELF | system calls | Ubuntu 24.04 |
| `aarch64-linux` | ELF | system calls | Ubuntu 24.04 on ARM |
| `x86_64-windows` | PE | functions of `kernel32`, `ntdll`, `ws2_32` and `bcryptprimitives` | Windows Server 2025 |
| `x86_64-macos` | Mach-O at fixed addresses | functions of `libSystem` | macOS 15, with Rosetta |
| `aarch64-macos` | Mach-O, moved by the system, signed ad hoc | functions of `libSystem` | macOS 15 |

What a system cannot do is an error that says so, never a silent difference.

## Checks
`.github/workflows/ci.yml` runs on every push to `main`, on pull requests and by hand. One job builds the compiler from a released one and makes the files of a release. Then each system runs the whole suite with its own file.

`release.yml` does the same on a tag `vX.Y.Z` and publishes those very files, with `LICENSE` and `THIRD-PARTY`. It refuses

- a tag that is not the version of the compiler, which stands in `compiler/compile.sn` and nowhere else,
- a version whose part of the [changelog](../../CHANGELOG.md) has no date,
- a source file with a notice of others that `THIRD-PARTY` does not name.

A version with a hyphen, such as `0.1.0-alpha.1`, is published as a preview.

## Checking a file
GitHub signs which commit and which workflow made each file:

```sh
gh attestation verify FILE --repo snacc-lang/snacc
```

This asks GitHub, for which `gh` has to be logged in. With the signature that is released beside the files it needs no login: add `--bundle snacc-VERSION.sigstore.json`.

The bytes do not depend on the machine, so `./build` at the same tag gives the same compiler.
