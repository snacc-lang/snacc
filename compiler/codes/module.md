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

## `use.name.shared`
A name is a package and a file.

## `package.file.constant`
What `package.sn` says of a package is not written out.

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
Two lines name one package, or one directory.

## `package.list.circle`
Packages use each other in circles.

## `raw.file.denied`
`raw` stands in a file that may not reach the machine.

```
f := (at: int) -> int { raw.word(at) }
```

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

## `foreign.function.library`
A function without a body does not say which library of C has it.

## `foreign.function.type`
A function of C takes or gives something that C has not.
