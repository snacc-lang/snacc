# std.io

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
