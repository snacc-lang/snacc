# Packages

A package is a directory with a `package.sn`, and code from others is a line in yours:

```parts
use std.package

uses := [
    package.Dir("json", "../json")
    package.Git("toml", "https://example.org/toml", rev = "4f2a...", hash = "9c01...")
]
```

How to use them is in [tools](../tools/packages.md). This is about what is not there.

## No build scripts
In many languages, installing a package runs its code on your machine with all of your rights. Here `package.sn` holds plain values and nothing that runs. A program can work things out while compiling, but that code [has no access to anything](isolation.md).

## No registry
A package is an address and a hash. The hash is over the files, so it doesn't matter where they came from, and any mirror will do. If an address is taken over, the files no longer fit and the build stops.

It has a price: you have to know the address, and nobody tells you when a version turns out to have a hole. A signed list of packages could help with both, and there is none so far.

## No lock file
Your `package.sn` names every package in the program once, also those that others bring along. So the list says how much code you depend on, and you read it in one go. It gets long when you depend on a lot, and we think that's fair.

`snacc package add` picks a version once and writes it down. A build never picks one, and never uses the network.

What a package says about its own dependencies is advice: what it was tested with. The program decides. There is one version of each, since two would give you two types called `json.Token`.

## Trust in one word
What a package can touch is in the signatures of its functions, so there are no permissions to read. The exception is `raw`, for memory and for C. A program has to write `raw = True` for each package that wants it, and `snacc package add` never does that for you.
