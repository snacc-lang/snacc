# The suite

`python3 tests/gate.py` runs everything that has to hold before a change lands. In parts:

| Command | Judges |
|---|---|
| `python3 tests/suite.py` | `bin/snacc` |
| `SNACC=/path/to/snacc python3 tests/suite.py` | another compiler |
| `python3 tests/suite.py matches` | only what has that word in its name |

Programs run with a runtime that checks sizes, spoils memory that was given back and never uses it again, and counts what is still alive. So a leak, a wrong free and a use after free are all found, in every case. The suite runs 8 processes of at most 1 GB each.

- `suite/*.test` are written by hand, one file per part of the spec. `misses.test` holds what broken compilers showed that nobody was watching.
- `families/` makes the cases that are too many to write, and `generated.py` lists them. A family works out every answer itself and never asks the compiler.
- `suite/said.txt` holds what each refusal says, word for word. `SNAPSHOTS=overwrite` takes what is said now.
- Every code in `docs/spec/refusals.md` must have a case written by hand, or the suite fails.

```
=== what this shows
program
>> expression
= the value it has to equal
>> expression
panics the code it panics with
>> expression
panics the code at 3:9 in half, lib.sn:7:5 in boom, 2 more
```

The places after `at` are all that the program has to name, the innermost first, up to the question itself. The case's own file goes without its name.

Instead of questions, a case can end with `refused code`, where `// here` marks the line that must be named and `refused code at 9` the column, or with `prints` and what `main` prints. `asked why f` instead of `prints` hands the program to the compiler with these words, and what follows is what it says, without the lines about `core`. `exits n` sets the exit code to expect, and `given one two` what follows the name of the program. `--- path.sn` starts another file; what stands before it is `main`. A case can also end with `tests`, or `tests "part"` for the tests whose name holds that, and then what the program of its tests prints; `exits 1` stands before it when one fails.
