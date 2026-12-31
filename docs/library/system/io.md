# std.io

| Name | Is |
|---|---|
| `Reader` | interface: `read(most: int) -> Result(List(u8), Error)`, at most so many bytes and nothing at the end |
| `Writer` | interface: `write(bytes: &List(u8)) -> Result((), Error)` |
| `Input` | `sys.stdin`, a `Reader` with `ready(within: int) -> Result(bool, Error)`: whether `read` would not wait, now or within so many nanoseconds. The end counts too. `is_piped()` says whether a pipe, a file or a socket is there, and no terminal or `/dev/null` |
| `Output` | `sys.stdout` and `sys.stderr`, a `Writer` with `print(text: str, end: str = "\n")` for people, which writes a line and panics when it cannot write and ends the program with 141, without a word, when the reader is gone, `is_tty()`, whether a person is likely to, and `dimensions()`, an `Option` of the `width` and `height` of the terminal in cells |
| `read_all(from: &Reader)`, `read_str(from)` | everything that comes, as `Result(List(u8), Error)`, or as a `str` |
| `write_str(to: &Writer, text: &str)` | `Result((), Error)` |
| `copy(from: &Reader, to: &Writer)` | `Result(int, Error)`: everything goes from one to the other, piece by piece |
| `lines(from: &Reader, max: int = int.max())` | goes through the lines, each a `Result(str, Error)`: `for line in io.lines(&sys.stdin) { sys.stdout.print("{line?}") }` in a function that gives a `Result`. It reads ahead, so whoever stops in the middle asks the same one for the rest: `next!()`, `exact!(count)` for so many bytes, `rest!()` for all of them. A line with more than `max` bytes, not counting its end, is `TooLong`, for what strangers send, and the next one is the line behind it |
| `buffered(to: &Writer)` | a buffered `Writer`, which tasks can share: what is written first leaves first. `flush()` writes the rest, and so does dropping it, which panics on an error |
| `Error` | `what`, the path or name it was about, and `kind`. Written out it says both, so nobody has to add the path |
| `Kind` | `NotFound`, `Denied`, `Exists`, `NotDir`, `IsDir`, `NotFile`, `NotEmpty`, `NotExec`, `NotLink`, `BadPath`, `Outside`, `CrossDevice`, `Busy`, `Full`, `TimedOut`, `Refused`, `Unreachable`, `UnknownHost`, `BadAddress`, `TooLong`, `TooManyOpen`, `Closed`, `Stopped`, which is what a wait in a [task](../concurrency/tasks.md) gives once its loop was left, `Corrupt`, for bytes that were changed or cut on the way, as only an encrypted stream can tell, `Alert(why)`, when the other side of such a stream said why it ends it, `Unsupported`, for what the system cannot do, or `Other(number)` |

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

The streams of a program:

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
