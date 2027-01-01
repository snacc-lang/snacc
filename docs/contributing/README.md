# Contributing

Thanks for looking in here. A bug report with a small program is worth a lot, and so is "I didn't understand this page". Both go to the [issues](https://github.com/snacc-lang/snacc/issues).

To change something, build the compiler, make the change with a case that shows it, and run the suite:

```sh
./build                                                     # bin/snacc, from a released one
(cd tests/vectors && ../../bin/snacc package fetch)         # once, what the suite compares with
bin/snacc build compiler --library library --out bin/next  # one from your sources
bin/snacc run tests --snacc bin/next                        # about 10,000 programs, a minute on many cores
```

For a larger change, open an issue first, so nobody works for nothing.

| Page | For |
|---|---|
| [compiler](compiler.md) | how it works, and where to look |
| [values](values.md) | which bits of a value are known in a register |
| [building](building.md) | the compiler to start from, and how to check it |
| [conventions](conventions.md) | the rules for code, messages and pages |
| [the suite](../../tests/README.md) | what it judges, and how to write a case |
| [releases](releases.md) | what one consists of, and how a file is checked |
| [roadmap](roadmap.md) | what comes in which version |
