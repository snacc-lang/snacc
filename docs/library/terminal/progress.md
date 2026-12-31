# std.terminal.progress

Bars and spinners below the lines that stay, on `sys.stderr`.

```parts
use std.terminal.progress

copy := (sys: &System, files: &List(str)) {
    board := progress.open(sys)
    bar := board.bar("copy", files.len())
    for file in files {
        bar.note(file)
        bar.add()
    }
    bar.done()
}
```

| Function | Gives |
|---|---|
| `progress.open(sys, quiet = False)` | a `Progress` on `sys.stderr`. With `quiet` nothing is drawn |
| `progress.new(&to, &clock, colors, quiet, plain)` | the same on anything with `write` and `dimensions` |
| `bar(name, total, bytes = False)` | a `Bar` with the share done, the rate and the time left. With `bytes` the numbers are sizes |
| `spinner(name)` | a `Bar` without a total |
| `print(text)` | writes a line that stays, above the bars |
| `clear()` | takes the bars away until their next change, before printing by other means |
| `bar.add(more = 1)`, `bar.set(done)`, `bar.note(text)` | move it, and say something behind it |
| `bar.tick()` | draws again, so that a spinner moves. No thread does it |
| `bar.done()` | leaves a line with what was done and how long it took. A `Bar` that is dropped leaves none |

It can be used from all tasks at once. Where there is no terminal, or `TERM` is `dumb`, each bar says a plain line every 10 s and one when it is done. The cursor is never hidden and stands below the bars, so a panic or Ctrl-C leaves them as they are and the shell goes on below. `sys.stdout.print` tears the picture when it goes to the same terminal: use `print`, or `clear` before it.

## Example

```test
use std.ansi
use std.io
use std.terminal.progress
use std.time

// Counts on `sys.stderr`, a line above the bar for each name.
copy := (sys: &System, names: &List(str)) {
    board := progress.open(sys)
    bar := board.bar("copy", names.len())
    spin := board.spinner("look")
    for name in names {
        board.print(name)
        bar.note(name)
        bar.add()
        bar.set(1)
        spin.tick()
    }
    board.clear()
    bar.done()
}
test "a board on anything that can be written to" {
    out := Nowhere(())
    clock := Still(())
    board := progress.new(&out, &clock, ansi.Colors(False), quiet = True)
    board.bar("x", 2).done()
}
Nowhere := (none: ()) {
    write := (&self, _: &List(u8)) -> Result((), io.Error) { Ok(()) }
    dimensions := (&self) -> Option((width: int, height: int)) { None }
}
Still := (none: ()) {
    now := (&self) -> int { 0 }
    steady := (&self) -> int { 0 }
    sleep := (&self, _: int) -> Result((), io.Error) { Ok(()) }
}
```

Several tasks move one bar. Where `sys.stderr` is no terminal, its lines are all that is said.

```
use std.io
use std.terminal.progress

main := (sys: System) -> Result((), io.Error) {
    board := progress.open(&sys, quiet = True)
    bar := board.bar("items", 100)
    for _ in sys.tasks.over(&List.repeat(1, 100), 8, (n) { bar.add(n), n }) { }
    bar.done()
    sys.stdout.print("done")
    Ok(())
}
```
```output
done
```
