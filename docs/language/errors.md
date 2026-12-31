# Errors

An error is something that goes wrong in a correct program, like a missing file. It is a value, which you handle or pass on. A panic is a mistake in the program, like an index outside a list or an overflow. It ends the program and [can't be caught](../design/errors.md).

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

A library returns its own variant type, so that the caller can match every case. A program that only reports errors uses `Result(str)`: the error type you leave out is `any Error`. A bare `Result` is for a function that returns nothing when it works.

`Error` is an interface with `str: (&self) -> str`. Every type that has it is an error, also `str` and `int`.

`==` does not compare an `any Error`, so a test of a `Result(str)` looks at the value: `greeting("ann") is Ok(text) and text == "hello ann"`.

## `?` passes an error on
`checked(name)?` means exactly

```parts
checked(name) is { Ok(v) => v, Err(e) => return Err(e) }
```

On an `Option` it is `Some(v) => v, None => return None`.

- `?` works on these two types only, in a function that returns the same one.
- It converts nothing by itself.
- An error goes into an `any Error` like any value does, and so does the error of a whole `Result`: a `Result(str, Broken)` can stand where a `Result(str)` is expected.
- To turn one error type into another, write `checked(name).map_err(Name)?`, where `Name` is a variant that holds a `Broken`.

## Adding context
`context` says what was being done. The outer context is printed first:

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
`main` returns nothing, a `Result` without a value, or an `int` from 0 to 255 as the exit code. Any other `int` panics. An error is written to standard error after `error: `, and the exit code is 1.

```
load := () -> Result(str, str) { Err("no such file") }

main := (sys: System) -> Result {
    text := load().context("read the settings")?
    sys.stdout.print(text)
    Ok(())
}
```
