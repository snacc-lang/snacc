# Building the compiler

snacc is written in snacc, so it takes a compiler to build one. `release/seed/` has one for each machine, packed with `gzip`:

```sh
./build                    # starts from release/seed/, makes bin/snacc
./build path/to/snacc      # starts from another compiler
```

The seed is older than the source around it. `./build` lets the compiler make itself until it writes the same bytes twice, so nothing of the seed is left in `bin/snacc`.

While you work on it, one step is enough: `bin/snacc build compiler --library library --out bin/next` makes a compiler out of your sources with the one that you have. `--library library` takes `core` and `std` from the sources too, and not from inside `bin/snacc`.

## A new seed
The source may use only what the seed can compile, and [the suite](../../tests/README.md) checks that. When the compiler wants to use something newer of the language itself, the seed is renewed first, in a commit that changes nothing else:

```sh
./build
bin/snacc build compiler --library library --out /tmp/snacc --target x86_64-linux
gzip -9nc /tmp/snacc > release/seed/x86_64.gz
```

and the same with `aarch64`. That happens at most once for each release, since every seed stays in the history for good.

## Whether you can trust it
A binary in a repository is a thing to be careful with. This one can be checked: the bytes that the compiler writes do not depend on the machine or the day. Go to the commit that brought the seed, run `./build` with a compiler you trust, and compare.

You need no such compiler: [bootstrap](https://github.com/snacc-lang/bootstrap) is an interpreter for snacc in Rust, written apart from this one. It runs the compiler from its source, lets it build itself, and compares that with what `./build` makes, byte for byte. It takes a minute or two.

The history alone is no way to build one. The first compiler was run by an interpreter in Python, and each one after it made the next, sometimes several within one commit.
