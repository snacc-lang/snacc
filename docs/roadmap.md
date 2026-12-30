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

## 0.1: the language and a library that one can count on
Blocks it:

| What | State |
|---|---|
| CI is green on all five systems on one commit | macOS and Windows were red over two of our tests, both are fixed |
| No known bug that gives wrong results or lets something in | open in `std.crypto` (three) and `std.compress` (two) |
| Interfaces that many programs will write against have their last form: `io.Reader`, `std.encoding`, names that mean the same thing twice | open |
| A borrow ends at its last use and not at the end of its block, and two fields of one value can be lent at once ([costs](decisions/costs.md)). It is what people meet on the first day | open |
| `release.yml` and the installers take `-alpha.N` and `-rc.N` | open |
| Every public name of `core` and `std` has a sentence, and `docs.missing` keeps it so | open, about 1000 |
| `std.crypto` says on its page and in its reference that nobody outside has audited it | open |
| Installing on a machine that never saw snacc, on each system, by the script that people will use | tested in the suite, not yet by hand |
| Where to report a bug or a hole, and the page that links the download | open, needs the owner |
| Three real programs | open, needs the owner for at least one |

Does not block it: the self-build in 0.1 s, callbacks from C, HTTP, coverage of tests, flame graphs, the prompt, speed that is within a few times of the best.

## 0.2: the network
HTTP/1.1 and HTTP/2, router, forms, cookies and WebSocket, callbacks, records by value and `--guard` for C, sums in types, regular expressions, `test --coverage`, `debug profile --flame`.

## Later
QUIC and HTTP/3, Noise, SQLite as a package, Unicode beyond width, time zones, TOML and CSV, records whose fields have their own size.

## Waits for the owner
- Secret types: whether `Secret(T)` comes at all, and when.
- Which program of theirs is written in snacc first.
- When the repository is opened, and where reports go.
