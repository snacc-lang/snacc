# Errors

A **panic** is a mistake in the program: an index outside a list, an overflow. It ends the program and cannot be caught. An **error** happens to a program that is right, and is a value.

## A function that can fail
```
Broken := Empty | TooLong(by: int) {
    str := (&self) -> str { self is { Empty => "it is empty", TooLong(by) => "it is {by} too long" } }
}

checked := (name: str) -> Result(str, Broken) {
    name.len() == 0 => Err(Empty)
    name.len() > 8 => Err(TooLong(by = name.len() - 8))
    Ok(name)
}

greeting := (name: str) -> Result(str) {
    good := checked(name).context("greet {name}")?
    Ok("hello {good}")
}
```

A library gives an enum, so that whoever calls it can match every variant. A program that only reports gives `Result(str)`: what is left out is `any Error`. `Result` alone is for a function that gives nothing when it works.

`Error` is an interface with `str: (&self) -> str`. Every type that has it is an error, a `str` and an `int` too.

## `?` passes an error on
`checked(name)?` means exactly

```parts
checked(name) is { Ok(v) => v, Err(e) => return Err(e) }
```

and on an `Option`, `Some(v) => v, None => return None`. It works for these two types, in a function that gives the same one. It converts nothing by itself. An error goes into an `any Error` like any value does, and so does the error of a whole `Result`: where a `Result(str)` is wanted, a `Result(str, Broken)` can stand. One enum does not become another: `checked(name).map_err(Name)?` does that, where `Name` is a variant that holds a `Broken`.

## Saying more
`context` says what was being done. The outer one is printed first:

```grammar
greet someone far away
  it is 8 too long
```

## Handling one
| On a `Result` | On an `Option` | Gives |
|---|---|---|
| `r.or(other)` | `o.or(other)` | the value, or `other` |
| `r.map(f)` | `o.map(f)` | the value changed by `f` |
| `r.map_err(f)` | | the error changed by `f` |
| `r.context(what)` | | the error with what was being done |
| `r.ok()` | | an `Option`, without the error |
| | `o.ok_or(error)` | a `Result` |
| `r.expect(why)` | `o.expect(why)` | the value, or a panic with `why`, and the error behind it |

A `Result` that nobody looks at is refused. `_ = f()` drops it on purpose.

## `main`
`main` gives nothing, a `Result` without a value, or an `int` from 0 to 255 as the exit code. Any other `int` panics. When that is an error, it is written to the standard error output after `error: `, and the exit code is 1.

```
load := () -> Result(str, str) { Err("no such file") }

main := (sys: System) -> Result {
    text := load().context("read the settings")?
    sys.stdout.print(text)
    Ok(())
}
```
