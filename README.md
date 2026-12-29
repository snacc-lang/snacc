<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/made/midnight/logo-dark.png">
    <img src="brand/made/midnight/logo.png" alt="snacc" width="380">
  </picture>
</h1>

A small language and its compiler, for Linux on x86-64 and 64-bit ARM. The compiler is written in snacc, compiles itself in about a second and fits in a bit under 2 MB (the library is in there as source, and about 100 KB of it all are there to explain what went wrong, yours or its own). No libc, no linker, no runtime to install. A hello world is about 8 KB.

```
main := (sys: System) {
    var total := 0
    for n in 1..11 { total += n * n }
    sys.stdout.print("the squares add up to {total}\n")
}
```

## Try it

```sh
./build                    # makes bin/snacc, put it on your PATH
snacc new hello
snacc run hello
```

`new` gives you a `hello/main.sn` with a test in it. `snacc test hello` runs that, `snacc build hello` leaves an executable in `hello/hello`, and `snacc --help` has the rest. If it refuses your program it says where, why, and often what to write instead.

It's one file. The standard library is in there too (as source), so there's nothing else to install.

`snacc package add NAME URL` gets a package with git and writes its commit and hash into your `package.sn`. There's no registry, and only `snacc package` ever touches the network. More in [packages](docs/spec/packages.md).

## The language

The spec is in [`docs/spec`](docs/spec/README.md). It's short, start with [philosophy](docs/spec/philosophy.md). [library](docs/spec/library.md) lists everything that is there before you write anything, [std](docs/spec/std.md) what you can ask for. Every command is in [commands](docs/commands.md). There are bigger programs in `bench/`, and the compiler itself is in `compiler/`.

It's young. The language still changes, and there is no macOS and no Windows.
