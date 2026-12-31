# Roadmap

What goes into which version, and how a version comes to be. What a release technically needs stands in [release](release.md).

## How a version comes to be
| Stage | What may change | It ends when |
|---|---|---|
| **Build** | everything | the list of the version is done, or what is left was moved to the next one |
| **Alpha**, `0.1.0-alpha.N` | interfaces, when a real program shows that one is wrong | three real programs that are not the compiler are written in it, and nothing that they ran into is open |
| **Candidate**, `0.1.0-rc.N` | bugs only. Each fix makes a new candidate | seven days in a row without a fix, with all five systems green on that very commit |
| **Release**, `0.1.0` | nothing: it is the last candidate with another number | the owner tags it |

- `main` is always in a state that could be an alpha: it only gets what passed the gate on both hosts. When CI is red on some system, that comes before everything else.
- A change that breaks programs gets a line in the changelog that says what to write instead, and a fix in `check --fix` where one can be made.
- After 0.1: a `0.N.0` when its list is done, with changes that break programs allowed, and `0.N.P` for bugs only, from the tag. A hole in security is a `0.N.P` at once.
- 1.0 comes after two versions in a row that broke nothing, with programs in use that somebody else wrote. From then on nothing breaks before 2.0.

## 0.1: the language, and a library that one can count on
Has to be in it:

| What | State |
|---|---|
| CI is green on all five systems on one commit | open |
| No known bug that gives wrong results or lets something in | none known |
| A borrow ends at its last use, and a method borrows only the fields it touches ([borrows](decisions/borrows.md)) | done |
| C: variadic functions and bindings for a header ([c](decisions/c.md)) | done |
| `--guard`, and the rules of [`raw`](spec/raw.md) in one page | done |
| HTTP/1.1 and HTTP/2, client and server, with routes, forms, multipart, cookies and WebSocket | done |
| `snacc repl`, a prompt that runs one expression after the other ([the REPL](decisions/repl.md)) | done |
| Regular expressions, with the classes of Unicode | done |
| `std.encoding` with JSON, hex, Base64, binary, TOML and CSV | done |
| `Secret(T)` for passwords, tokens and keys | done |
| Small fields of a record share words, so three `u8` take 4 bytes and not 24 ([layout](decisions/layout.md)) | done |
| Sums in types ([sums](decisions/sums.md)) | done |
| `@Inline(Always)` and `@Inline(Never)` | done |
| `test --coverage`, `profile cpu --flame`, `profile memory` | done |
| Every public name of `core` and `std` has a sentence, and `docs.missing` keeps it so | done |
| `release.yml` and the installers take `-alpha.N` and `-rc.N` | done |
| Installing on a machine that never saw snacc, on each system | tested in the suite, not yet by hand |
| The editor and `--watch` work out only what changed, in memory | open |
| Real programs: `forage`, `pantry`, `cheeks` and `nibble` | written, and the alpha asks that nothing they ran into is open |

QUIC is done. HTTP/3 comes if it is ready by then, and does not hold the version up.

The repository opens with the first alpha, and bugs are reported there from then on.

## 0.2: snacc without a system
`--target x86_64-none` and `aarch64-none`: an image that boots in a virtual machine, with the program as the only thing in it. The outside world is `System` already, so the kernel is one more implementation of it, beside those for Linux, macOS and Windows, and a program that never asks for the network has no driver for it.

## Later
SQLite as a package, the self-build in 0.1 s.

## Waits for the owner
- Where a hole in security is reported in private.
