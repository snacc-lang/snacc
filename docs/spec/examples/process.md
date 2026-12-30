# std.process

```
use std.io
use std.process
use std.strings
use std.time

main := (sys: System) -> Result((), io.Error) {
    if sys.args() == ["again"] { exit(4) }
    if sys.args() == ["waits"] {
        caught := sys.signals.catch(&[process.Terminate])?
        sys.stdout.print("ready\n")
        sys.stdout.print("{caught.wait()?}\n")
        return Ok(())
    }
    sys.stdout.print("{sys.process.current()?.run(&["again"])?}\n")
    sh := sys.process.program("sh")?
    sys.stdout.print("{sh.run(&["-c", "exit 3"])?}\n")
    got := sh.capture(&["-c", "cat; echo $NAME"], process.Options(stdin = "in ", env = process.Patch([("NAME", "value")]), timeout = Some(10 * time.second)))?
    sys.stdout.print("{got.code}, {got.stdout.trim()}\n")
    // One that goes on beside this program.
    mut child := sh.start(&["-c", "sleep 10"])?
    sys.stdout.print("{child.poll!()?}\n")
    child.signal(process.Terminate)?
    sys.stdout.print("{child.wait!()?.code}\n")
    // One that is talked to.
    mut cat := sys.process.program("cat")?.stream(&[])?
    cat.write(&"line".bytes())?
    sys.stdout.print("{str.from(&cat.read(100)?)}\n")
    cat.close_stdin!()
    sys.stdout.print("{cat.wait!()?}\n")
    // One out of memory, as a compiler would run what it made. These bytes are no program.
    sys.stdout.print("{sys.process.from_bytes("held", &[1, 2, 3])?.run(&[]) is Err(_)}\n")
    sys.stdout.print("{sys.env.get("PATH") is Some(_)} {sys.env.names().has("PATH")}\n")
    // One that is asked to end, and does so by itself.
    mut asked := sys.process.current()?.stream(&["waits"])?
    _ = asked.read(100)?
    asked.signal(process.Terminate)?
    sys.stdout.print("{str.from(&asked.read(100)?).trim()} {asked.wait!()?}\n")
    Ok(())
}
```
```output
4
3
0, in value
None
143
line
0
True
True True
Terminate 0
```
