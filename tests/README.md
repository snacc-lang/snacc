# The suite

`python3 tests/suite.py` runs everything; `python3 tests/suite.py choices` runs what has that word in its name.

- `suite/*.test` are written by hand, one file per part of the spec.
- `generated.py` makes the families that are too large to write. It works out every answer itself and never asks `reference/`.
- Every code in `docs/spec/refusals.md` must have a case written by hand, or the suite fails.

```
=== what this shows
program
>> expression
= the value it has to equal
>> expression
stops the code it stops with
```

Instead of questions, a case can end with `refused code`, where `// here` marks the line that must be named, or with `prints` and what `main` prints. `exits n` sets the exit code to expect. `--- path.sn` starts another file; the part before it is `main`.
