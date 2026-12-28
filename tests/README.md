# The suite

`python3 tests/gate.py` runs everything that has to hold before a change lands. In parts:

| Command | Judges |
|---|---|
| `python3 tests/suite.py` | `reference/` |
| `SNACC=$PWD/bin/snacc python3 tests/suite.py` | the compiler |
| `python3 tests/suite.py choices` | only what has that word in its name |

The compiler is judged with a runtime of its own: it checks sizes, spoils memory that was given back and never uses it again, and counts what is still alive. So a leak, a wrong free and a use after free are all found, in every case. The suite runs 8 processes of at most 1 GB each.

- `suite/*.test` are written by hand, one file per part of the spec. `misses.test` holds what `sabotage.py` found nobody watching.
- `families/` makes the cases that are too many to write, and `generated.py` lists them. A family works out every answer itself and never asks `reference/`.
- `suite/said.txt` holds what each refusal says, word for word. `SNAPSHOTS=overwrite` takes what is said now.
- Every code in `docs/spec/refusals.md` must have a case written by hand, or the suite fails.

```
=== what this shows
program
>> expression
= the value it has to equal
>> expression
stops the code it stops with
```

`python3 tests/sabotage.py 250 1` measures the suite: it breaks `reference/` in 250 random places, one at a time, and lists the breaks that no case notices. The second number picks the places.

Instead of questions, a case can end with `refused code`, where `// here` marks the line that must be named and `refused code at 9` the column, or with `prints` and what `main` prints. `asked why f` instead of `prints` hands the program to the compiler with these words, and what follows is what it says, without the lines about `core`. `exits n` sets the exit code to expect, and `given one two` what follows the name of the program. `--- path.sn` starts another file; the part before it is `main`.
