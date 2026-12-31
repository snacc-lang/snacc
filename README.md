<h1 align="center">
  <img src="brand/made/midnight/logo.png#gh-light-mode-only" alt="snacc" width="380">
  <img src="brand/made/midnight/logo-dark.png#gh-dark-mode-only" alt="snacc" width="380">
</h1>

A friendly little programming language, for Linux, macOS and Windows. The compiler is written in snacc and compiles itself. It's one file with the library and all tools inside, and the programs it makes need nothing installed: no libc, no linker, no runtime.

```snacc
main := (sys: System) {
    mut total := 0
    for n in 1..11 { total += n * n }
    sys.stdout.print("the squares add up to {total}")
}
```

## Install

```sh
git clone https://github.com/snacc-lang/snacc
cd snacc && ./build            # makes bin/snacc
cp bin/snacc ~/.local/bin/     # or anywhere on your PATH
```

From 0.1.0-alpha.1 on (not out yet), each release also has a script that fetches the compiler for your machine, checks its hash and puts it into `~/.local/bin` (`%LOCALAPPDATA%\snacc` on Windows):

```sh
curl -fsSL https://snacc.bar/install.sh | sh
```

On Windows it's `irm https://snacc.bar/install.ps1 | iex`. By hand: take `snacc-VERSION-TARGET` and `SHA256SUMS` from the [releases](https://github.com/snacc-lang/snacc/releases), compare the hash, rename the file to `snacc` and `chmod +x` it.

## Try it

```sh
snacc package new hello  # a directory with a program and a test
snacc run hello  # compiles it and runs it
```

`new` gives you a `hello/main.sn` with a test in it. `snacc test hello` runs that, `snacc build hello` leaves an executable in `hello/hello`, and `snacc --help` has the rest. If it refuses your program it says where, why, and often what to write instead.

There are Windows and macOS targets too (`--target x86_64-windows`, `x86_64-macos` and `aarch64-macos`), and CI runs the test suite on a real Windows and a real Mac. The Intel Mac one runs there with Rosetta and has never seen an Intel Mac, so expect surprises.

It's one file. The standard library is in there too (as source), so there's nothing else to install.

`snacc package add NAME URL` gets a package with git and writes its commit and hash into your `package.sn`. There's no registry, and only `snacc package` ever touches the network. More in [packages](docs/spec/packages.md).

## The language

New here? [start](docs/start.md) installs it and reads your first error, the [tour](docs/tour.md) is the language in ten short examples, and the [cookbook](docs/cookbook/README.md) has files, command lines, JSON, HTTP, processes, tests and C. The spec is in [`docs/spec`](docs/spec/README.md), start with [philosophy](docs/spec/philosophy.md). [library](docs/spec/library.md) lists everything that is there before you write anything, [std](docs/spec/std.md) what you can ask for. Every command is in [commands](docs/commands.md).

In `programs/` there are three real ones: [forage](programs/forage/README.md) (ripgrep, but in snacc), [pantry](programs/pantry/README.md) (serves a directory over HTTP) and [cheeks](programs/cheeks/README.md) (what fills your disk).

It's young, and the language still changes.

## License

Boost Software License 1.0, see [LICENSE](LICENSE). `std` ends up inside every program you compile, and this license asks nothing of compiled programs: they are yours, and you don't have to mention snacc anywhere. Some modules of `std` come from others (floats and their text, hashes, AES, Unicode tables) and keep their terms, which count for a program that uses them: [THIRD-PARTY](THIRD-PARTY).
