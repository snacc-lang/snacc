# Modules and packages

## `use.file.unknown`
There is no such file.

```
use nowhere
```

## `use.module.unknown`
`std` has no such module.

```
use std.string
```

## `use.package.private`
A path goes into a package, of which others see only its `package.sn`.

## `use.package.test`
A package that stands in `tests` is used outside of a test. Whoever uses this package does not get it.

## `use.name.shared`
A name is a package and a file.

## `package.file.constant`
What `package.sn` says of a package is not written out.

## `package.name.unknown`
`package.sn` gives a list, a record or a field a name that nobody reads. In a package that was made
with a newer snacc it is no mistake.

## `package.snacc.newer`
A package was made with a newer snacc, and something in it is refused. Most likely it is right, and
this compiler does not know it yet.

## `package.about.different`
The files that a line names are another package or another version than it says.

## `package.about.apart`
The `about` of a `package.sn` is read before the rest of the file. It stands alone at the start of
a line, and there is one of it.

## `package.owner.reserved`
Packages of `snacc` come from `https://github.com/snacc-lang/`, and this one does not.

## `package.setting.invalid`
`package.sn` has a setting that does not exist, or a value out of range.

## `package.dir.unknown`
There is no package in that directory.

## `package.store.absent`
A package from an address is not on this machine.

## `package.store.changed`
The files of a package in the store are not those of its hash.

## `package.list.missing`
A package uses one that the program does not name.

## `package.list.twice`
Two lines name one package or one directory, or files would write one word for two packages.

## `package.list.circle`
Packages use each other in circles.

## `parallel.capture.effect`
Something with an effect, or a function or `any` that may have one, is used in parallel.

```
use std.parallel
main := (sys: System) {
    _ = parallel.map(&[1, 2], (n) { sys.stdout.print(n.str()) })
}
```

## `main.function.missing`
A program has no `main` in its first file.

## `main.function.shape`
`main` is no function.

```
main := 3
```

## `main.function.parameters`
`main` takes something else than `sys: System`.

```
main := (names: List(str)) { _ = names }
```

## `main.function.result`
`main` returns something that is no end of a program.

```
main := () -> str { "done" }
```
