# Roadmap

What is in 0.1, what comes after it, and how a version comes to be. snacc is young: until 0.1 anything can change.

## 0.1: the language, and a library that one can count on
What is still missing:

- one commit on which all five systems are green
- installing by hand on a machine that never saw snacc, on each system. The suite does it already
- an editor and `--watch` that work out only what changed
- nothing open that the real programs in `examples/` ran into

The [changelog](../../CHANGELOG.md) has what is done. HTTP/3 comes along if it is ready by then, and does not hold the version up.

## 0.2: snacc without a system
`--target x86_64-none` and `aarch64-none`: an image that boots in a virtual machine, with the program as the only thing in it. The outside world is `System` already, so the kernel is one more implementation of it, beside those for Linux, macOS and Windows. A program that never asks for the network has no driver for it.

## Later
SQLite as a package, and a compiler that builds itself in 0.1 s.

## How a version comes to be
| Stage | What may change | It ends when |
|---|---|---|
| Build | everything | the list above is done, or the rest was moved to the next version |
| Alpha, `0.1.0-alpha.N` | interfaces, when a real program shows that one is wrong | three real programs that are not the compiler are written in it, and nothing that they ran into is open |
| Candidate, `0.1.0-rc.N` | bugs only. Each fix makes a new candidate | seven days in a row without a fix, with all five systems green on that commit |
| Release, `0.1.0` | nothing: it is the last candidate with another number | |

- A change that breaks programs gets a line in the changelog that says what to write instead, and a fix in `snacc check --fix` where one can be made.
- After 0.1, a `0.N.0` may break programs, and a `0.N.P` only fixes bugs. A hole in security is a `0.N.P` at once.
- 1.0 comes after two versions in a row that broke nothing, with programs in use that somebody else wrote. From then on nothing breaks before 2.0.
