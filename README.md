<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/logo-dark.png">
    <img src=".github/logo.png" alt="snacc" width="360">
  </picture>
</p>

<p align="center">A friendly little programming language.</p>

<p align="center">
  <a href="https://snacc.bar">Website</a> &nbsp;&nbsp;
  <a href="docs/tour.md">Tour</a> &nbsp;&nbsp;
  <a href="docs/guide/README.md">Cookbook</a> &nbsp;&nbsp;
  <a href="https://snacc.bar/manual">Docs</a>
</p>

```
Snack := Acorn | Seeds(int) | Leftovers(str)

describe := (snack: Snack) -> str {
    snack is {
        Acorn => "an acorn"
        Seeds(n) => "{n} seeds"
        Leftovers(from) => "leftovers from {from}"
    }
}

main := (sys: System) {
    for snack in [Acorn, Seeds(12), Leftovers("lunch")] {
        sys.stdout.print("found {describe(snack)}")
    }
}
```

Forget one of the snacks, and snacc tells you what to write:

```refused
main.sn:4:5: not covered: Seeds(_) [match.arm.missing]
  4 |     snack is {
    |     ^^^^^
  try: add what is missing
    6 |         Leftovers(from) => "leftovers from {from}"
    7 |         Seeds(_) => panic("unexpected Seeds(_)")
```

A few things we like about it:

- **It's one file.** Compiler, library, formatter, tests, docs and editor support are all in there.
- **Your programs are small and stand alone.** Hello world is about 20 kB and needs nothing installed.
- **Memory takes care of itself**, without a garbage collector.
- **You can see what a function touches.** Files, the network and the clock come in through `sys`, so one that doesn't get it can't reach them.
- **It's written in snacc**, and builds itself in about a second.

## Getting started

On Linux and macOS:

```sh
curl -fLO https://snacc.bar/install.sh
less install.sh    # what it does
sh install.sh
```

On Windows, in PowerShell:

```sh
irm https://snacc.bar/install.ps1 -OutFile install.ps1
more install.ps1
powershell -ExecutionPolicy Bypass -File install.ps1
```

It's one file, in `~/.local/bin` or in `%LOCALAPPDATA%\snacc`. You can also [download it by hand](https://github.com/snacc-lang/snacc/releases), or [build it yourself](docs/contributing/building.md).

Then make something:

```sh
snacc package new hello
snacc run hello
```

It can also make programs for Windows, macOS, WebAssembly and machines without an operating system.

From here, the [tour](docs/tour.md) shows the language in a few short examples, and [editors](docs/tools/editors.md) has the setup for VS Code, Neovim and Helix. In [`examples/`](examples) there are small programs to start from, and a few big ones to get lost in: a search tool, a file server and a disk usage viewer.

## Still young

snacc is an alpha, so your program from today may need a small fix tomorrow. If something breaks or reads badly, [open an issue](https://github.com/snacc-lang/snacc/issues), we'd love to hear it. [Contributing](https://github.com/snacc-lang/.github/blob/main/CONTRIBUTING.md) has the rest.

## How it's made

snacc is made with care, for the fun of it, and we're picky about how it feels. We use AI tools along the way, and everything has to pass the same checks whoever or whatever typed it: more than 10,000 test programs, random ones that look for mistakes nobody thought of, and [bootstrap](https://github.com/snacc-lang/bootstrap), which builds the compiler a second way and compares the two byte for byte. For your own changes there are [a few rules](https://github.com/snacc-lang/.github/blob/main/CONTRIBUTING.md#using-ai).

**Nobody from outside has audited the crypto yet.** It passes the test vectors of NIST and Wycheproof, and we look for secrets that leak through timing, but that doesn't replace someone who does this for a living. Until then, don't protect anything important with it. If you are that someone, [we'd love to hear from you](https://github.com/snacc-lang/snacc/security).

## License

[The Unlicense](LICENSE). snacc is in the public domain, so do whatever you want with it, no need to mention us. A few parts of the library come from other people and keep their own terms, see [THIRD-PARTY](THIRD-PARTY).
