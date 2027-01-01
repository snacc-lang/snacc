# std.io

Streams of bytes, the program's standard streams, and the error type that files, processes and the network share.

## Streams

| Name | Is |
|---|---|
| `Reader` | interface: `read(most: int) -> Result(List(u8), Error)` |
| `Writer` | interface: `write(bytes: &List(u8)) -> Result((), Error)` |

`read` returns at most `most` bytes, and nothing at the end.

## Standard streams

| Name | Is |
|---|---|
| `Input` | `sys.stdin`, a `Reader` |
| `Output` | `sys.stdout` and `sys.stderr`, a `Writer` |

`Input` also has:

- `ready(timeout: int) -> Result(bool, Error)`: whether `read` would not wait, now or within that many nanoseconds. The end counts too.
- `is_piped()`: whether it is a pipe, a file or a socket, and not a terminal or `/dev/null`.

`Output` also has:

- `print(text: str, end: str = "\n")`: writes a line of text for people. It panics when it cannot write. When the reader is gone, the program ends quietly with exit code 141, or 1 as a [WebAssembly](../../tools/wasm.md) module, which cannot end with 141.
- `is_tty()`: whether a person is likely to read it.
- `dimensions()`: an `Option` of the `width` and `height` of the terminal in cells.

## Functions

| Function | Returns |
|---|---|
| `read_all(from: &Reader)` | all that comes, as `Result(List(u8), Error)` |
| `read_str(from)` | the same as a `str` |
| `write_str(to: &Writer, text: &str)` | `Result((), Error)` |
| `copy(from: &Reader, to: &Writer)` | `Result(int, Error)`. Copies everything, piece by piece |
| `lines(from: &Reader, most: int = int.max())` | the lines, each a `Result(str, Error)` |
| `buffered(to: &Writer)` | a buffered `Writer` |

Loop over lines in a function that returns a `Result`: `for line in io.lines(&sys.stdin) { sys.stdout.print("{line?}") }`.

- `lines` reads ahead. If you stop in the middle, ask the same value for the rest: `next!()`, `exact!(count)` for that many bytes, or `rest!()` for all of them.
- A line ends with `\n` or `\r\n`, and the last one may not. `has_newline()` says whether the line `next!` gave last did, and so, after the last one, whether the text did.
- A line with more than `most` bytes, not counting its end, is `TooLong`, and the next one is the line after it. Set `most` for what strangers send.
- Tasks can share a buffered writer, and what is written first leaves first. `flush()` writes the rest. So does dropping it, which panics on an error.

## Errors

An `Error` has `what`, the path or name it was about, and `kind`. Printed, it shows both, so you do not have to add the path.

| `Kind` | When |
|---|---|
| `NotFound`, `Denied`, `Exists`, `NotDir`, `IsDir`, `NotFile`, `NotEmpty`, `NotExec`, `NotLink`, `BadPath`, `Outside`, `CrossDevice`, `Busy`, `Full` | files and processes |
| `TimedOut`, `Refused`, `Unreachable`, `UnknownHost`, `BadAddress`, `Closed` | the network |
| `TooLong`, `TooManyOpen` | a limit |
| `Stopped` | a wait in a [task](../concurrency/tasks.md) once its loop was left |
| `Corrupt` | bytes were changed or cut on the way, which only an encrypted stream can tell |
| `Alert(why)` | the other side of such a stream said why it ends it |
| `Unsupported` | the system cannot do it |
| `Other(number)` | anything else |

## Example

```test
use std.io
use std.strings
use std.testing

test "all at once" {
    io.read_str(&testing.input("one"))? == "one"
    io.read_all(&testing.input("one"))? == "one".bytes()
    out := testing.output()
    io.copy(&testing.input("one", chunk = 2), &out)? == 3
    io.write_str(&out, " two")?
    out.str() == "one two"
}
test "line by line" {
    from := testing.input("size 3\nabcrest")
    mut lines := io.lines(&from)
    lines.next!() == Some(Ok("size 3"))
    lines.exact!(3)? == "abc".bytes()
    lines.rest!()? == "rest".bytes()
}
test "the end of the text" {
    for (text, ends) in [("a\n", True), ("a\nb", False), ("\n", True), ("", False)] {
        from := testing.input(text)
        mut lines := io.lines(&from)
        while lines.next!() is Some(_) { }
        lines.has_newline() == ends
    }
}
test "written in larger pieces" {
    out := testing.output()
    to := io.buffered(&out)
    to.write(&"a".bytes())?
    out.str() == ""
    to.flush()?
    out.str() == "a"
}
test "what went wrong" {
    error := io.Error("a.txt", io.NotFound)
    error.str().starts_with("a.txt: ")
    error.kind == io.NotFound
    io.read_str(&testing.input("on", error = Some(io.Closed))) is Err(_)
}
```

The standard streams of a program:

```
use std.io
use std.time

main := (sys: System) -> Result((), io.Error) {
    if sys.stdin.ready(time.second)? { sys.stdout.print("{sys.stdin.read(100)?.len()} bytes") }
    sys.stdout.print("terminal: {sys.stdout.is_tty()}, columns: {sys.stdout.dimensions() is Some(_)}, piped: {sys.stdin.is_piped()}")
    Ok(())
}
```
```output
0 bytes
terminal: False, columns: False, piped: True
```
