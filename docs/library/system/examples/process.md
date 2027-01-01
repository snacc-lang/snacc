# std.process

A program that uses most of [std.process](../process.md): it runs, captures, streams and signals other programs.

```
use std.io
use std.process
use std.strings
use std.time

main := (sys: System) -> Result((), io.Error) {
    if sys.args() == ["again"] { exit(4) }
    if sys.args() == ["waits"] {
        caught := sys.signals.catch(&[process.Terminate])?
        sys.stdout.print("ready")
        sys.stdout.print("{caught.wait()?}")
        return Ok(())
    }
    if sys.args() == ["chats"] { while { sys.stdout.print("again") } }
    if sys.args() == ["drawn"] {
        if sys.stdout.dimensions() is Some((width, height)) { sys.stdout.print("{width}x{height}") }
        return Ok(())
    }
    if sys.args() == ["alone"] {
        sys.stdout.print("{sys.env.get("ONLY").or("")} {sys.env.get("PATH") is None}")
        return Ok(())
    }
    sys.stdout.print("{sys.process.current()?.run(&["again"])?}")
    sh := sys.process.program("sh")?
    sys.stdout.print("{sh.run(&["-c", "exit 3"])?}")
    got := sh.capture(&["-c", "cat; echo $NAME"], process.Options(stdin = "in ", env = process.Patch([("NAME", "value")]), timeout = Some(10 * time.second)))?
    sys.stdout.print("{got.code}, {got.stdout.trim()}")
    // None of the variables around this program.
    bare := process.Options(env = process.Patch([("ONLY", "this")], clear = True))
    _ = sys.process.current()?.run(&["alone"], bare)?
    // One that goes on beside this program.
    mut child := sh.start(&["-c", "sleep 10"])?
    sys.stdout.print("{child.poll!()?}")
    child.signal(process.Terminate)?
    sys.stdout.print("{child.wait!()?.code}")
    // One that writes where this program does, and is ended with all that it started.
    mut heard := sh.spawn(&["-c", "echo spawned"])?
    sys.stdout.print("{heard.status!()?}")
    mut both := sh.spawn(&["-c", "sleep 20 & wait"])?
    sys.stdout.print("{both.stop!(time.second)? != 0}")
    // The bytes of one that writes much, without a copy as text.
    mut much := sh.start(&["-c", "echo many"])?
    sys.stdout.print("{much.status!()?}, {much.output()?.len()}")
    // One that is talked to.
    mut cat := sys.process.program("cat")?.stream(&[])?
    waits := not cat.ready(0)?
    cat.write(&"line".bytes())?
    sys.stdout.print("{waits and cat.ready(10 * time.second)?}")
    sys.stdout.print("{str.from(&cat.read(100)?)}")
    // As much as it takes in a second, which for so little is all.
    sys.stdout.print("{cat.write_within(&"more".bytes(), time.second)?} {cat.pid() > 0}")
    cat.close_stdin!()?
    sys.stdout.print("{cat.status!()?}")
    // A copy of this program, which has its memory and changes only its own.
    mut held := [1, 2, 3]
    copied := sys.process.fork() is {
        Ok(None) => { held.push!(4), sys.stdout.print("{held.len()}"), exit(5) }
        Ok(Some(copy)) => { mut one := copy, Some(one.wait!()?) }
        Err(_) => None
    }
    here := copied.map((it) { (it.code, it.stdout.trim().copy(), held.len()) })
    sys.stdout.print("{here == { process.system == "windows" => None, Some((5, "4", 3)) }}")
    // One out of memory, as a compiler would run what it made. These bytes are no program.
    sys.stdout.print("{sys.process.from_bytes("held", &[1, 2, 3])?.run(&[]) is Err(_)}")
    sys.stdout.print("{sys.env.get("PATH") is Some(_)} {sys.env.names().has("PATH")} {sys.env.temp() != ""}")
    // One that is asked to end, and does so by itself. Windows ends it at once.
    mut asked := sys.process.current()?.stream(&["waits"])?
    _ = asked.read(100)?
    asked.signal(process.Terminate)?
    said := str.from(&asked.read(100)?).trim().copy()
    // One that finds a terminal. That of Windows draws, so there is more than these words.
    mut tty := sys.process.current()?.terminal(&["drawn"], (100, 30))?
    sys.stdout.print("{io.read_str(&tty)?.has("100x30")} {tty.status!()?}")
    // As when a window is dragged.
    tty.resize((80, 24))?
    // One whose stderr is read by itself, and how it ended: with a code, or by a signal.
    mut told := sh.stream(&["-c", "echo wrong >&2; exit 139"], apart = True)?
    while {
        told.read_either(100, Some(10 * time.second))? is {
            process.Stderr(all) => sys.stdout.print("stderr: {str.from(&all)}", end = "")
            process.Stdout(_) | process.Silent => ()
            process.Over => break
        }
    }
    sys.stdout.print("{told.ending!()?}")
    wanted := { process.system == "windows" => ("", 143), ("Terminate", 0) }
    sys.stdout.print("{(said, asked.status!()?) == wanted}")
    // One that would never end, up to so many bytes.
    mut chat := sys.process.current()?.stream(&["chats"])?.limited(100_000, 5 * time.second)
    chat.moved!()
    mut is_done := False
    while not is_done {
        chat.next!()? is {
            process.Bytes(_) | process.Quiet => ()
            process.TooMuch => { sys.stdout.print("too much"), is_done = True }
            process.Done | process.TooSilent => { is_done = True }
        }
    }
    // One that is asked to end, and is ended when it does not listen.
    mut last := sys.process.current()?.stream(&["waits"])?
    _ = last.read(100)?
    sys.stdout.print("{last.stop!(10 * time.second)? == { process.system == "windows" => 143, 0 }}")
    Ok(())
}
```
```output
4
3
0, in value
this True
None
143
spawned
0
True
0, 5
True
line
4 True
0
True
True
True True True
True 0
stderr: wrong
Exited(139)
True
too much
True
```
