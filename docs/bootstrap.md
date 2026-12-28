# The first compiler

snacc is written in snacc, so `./build` starts from a compiler that is there: `bin/snacc`, or the one that it is given, `./build path/to/snacc`.

Without any, it can be made from the history of this repository. Every revision is built by the one before it, except where the language changed so much that a revision in between was written for it:

| Revision | Built by | Speaks | Is written in |
|---|---|---|---|
| `docs: draft 3 is accepted, ...` | `./build`, which runs its `reference/`, an interpreter in Python | draft 2 | draft 2 |
| `feat: a bridge that speaks draft 3 ...` | `snacc build compiler --out bridge` with the one above | draft 3 | draft 2 |
| those after it | `./build` with the one before | draft 3 | draft 3 |
| `feat: a bridge whose library ...` | `snacc build compiler --out bridge` with the one before | draft 3 | the `System` of before, which its own library no longer has |
| everything after it | `./build` with the one before | draft 3 | draft 3 |

The library no longer needs such steps: `./build` gives `--library compiler`, so that the source is compiled with the `core` and `std` next to it.

Each step gives the same bytes on every machine.
