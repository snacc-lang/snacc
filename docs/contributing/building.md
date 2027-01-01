# Building the compiler

snacc is written in snacc, so it takes a compiler to build one. You need Linux on x86-64 or 64-bit ARM, `sh`, and `curl` or `wget`:

```sh
./build                    # starts from a released compiler, makes bin/snacc
./build path/to/snacc      # starts from another one, and fetches nothing
```

`release/first.sh` names the released compiler with its address and its SHA-256, fetches it once into `bin/`, and refuses any other. It is older than the source around it. `./build` lets the compiler make itself until it writes the same bytes twice, so nothing of the first one is left in `bin/snacc`.

While you work on it, one step is enough: `bin/snacc build compiler --library library --out bin/next` makes a compiler out of your sources with the one that you have. `--library library` takes `core` and `std` from the sources too, and not from inside `bin/snacc`.

## A newer first compiler
The source may use only what the first compiler can compile, and [the suite](../../tests/README.md) checks that. When the compiler wants to use something newer of the language itself, that has to be in a release before. Then `release/first.sh` gets the address and the hashes of that release, in a commit that changes nothing else.

## Whether you can trust it
A binary that builds a compiler is a thing to be careful with. This one can be checked: the bytes that the compiler writes do not depend on the machine or the day. Run `./build` with a compiler you trust, and compare.

You need no such compiler: [bootstrap](https://github.com/snacc-lang/bootstrap) is an interpreter for snacc in Rust, written apart from this one. It runs the compiler from its source, lets it build itself, and compares that with what `./build` makes, byte for byte. It takes a minute or two.

The history alone is no way to build one. The first compiler was run by an interpreter in Python, and each one after it made the next, sometimes several within one commit.
