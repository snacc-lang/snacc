<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/made/midnight/logo-dark.png">
    <img src="brand/made/midnight/logo.png" alt="snacc" width="380">
  </picture>
</h1>

A small language and its compiler, for x86-64 Linux. The compiler is written in snacc, compiles itself in about 0.1 s and fits in 461 KB (about 100 of them are there to explain what went wrong, yours or its own). No libc, no linker, no runtime to install. A hello world is about 2 KB.

It also searches its own machine code for cheaper instructions, proves that they do the same thing, and rebuilds itself with them (`search/`, if you're curious).

```
main = (system: System) {
    var total = 0
    for n in 1..11 { total := total + n * n }
    system.out.print("the squares add up to {total}\n")
}
```

## Try it

Put a program in its own folder as `main.sn`, then:

```sh
mkdir -p hello && $EDITOR hello/main.sn
./bundle hello/main.sn | bin/snacc > hello/hello
chmod +x hello/hello && ./hello/hello
```

`bundle` glues your files together (every `.sn` next to `main.sn` is a module), and the compiler reads that from stdin and writes an executable to stdout. If it refuses your program it says where, why, and often what to write instead.

No `bin/snacc` yet? `./build` makes one.

## The language

The spec is in [`docs/spec`](docs/spec/README.md). It's short, start with [philosophy](docs/spec/philosophy.md). [library](docs/spec/library.md) lists everything that is there before you write anything. There are bigger programs in `bench/`, and the compiler itself is in `compiler/`.

It's young. The language still changes, and there is no package manager, no editor support and no Windows or ARM.
