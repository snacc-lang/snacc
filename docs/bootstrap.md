# The first compiler

snacc is written in snacc, so it takes a compiler to build one. `seed/` has one for each machine, packed with `gzip`, and `./build` starts from it. `./build path/to/snacc` starts from another.

The seed is older than the source around it. `./build` lets the compiler make itself until it writes the same bytes twice, so nothing of the seed is left in `bin/snacc`.

## A new seed
The source may use only what the seed can compile. `snacc run tests` checks that. When the compiler wants to use something newer of the language itself, the seed is renewed first, in a commit that changes nothing else:

```sh
./build
bin/snacc build compiler --library compiler --out /tmp/snacc --target x86_64-linux
gzip -9nc /tmp/snacc > seed/x86_64.gz
```

and the same with `aarch64`. The bytes do not depend on the machine or the day, so anybody can check a seed: go to the commit that brought it, run `./build` with a compiler you trust, and compare.

## Where it came from
| Decided | Why |
|---|---|
| A binary stands in the repository | A clone builds without a download, and there is no second compiler in another language to keep. Zig does the same |
| It is renewed once per release at most | Each renewal stays in the history for good, at about 3 MB for both machines. What a new part of the language makes nicer waits in the compiler until the next one |
| The history is no way to build one | The first compiler was run by an interpreter in Python, and each one after it made the next. Some revisions stand for several of those steps at once, so that a compiler of before them cannot build them |
