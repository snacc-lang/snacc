# std.terminal.progress

Progress bars and spinners on `sys.stderr`, below the lines that stay.

```parts
use std.terminal.progress

copy := (sys: &System, files: &List(str)) {
    board := progress.open(&sys.stderr, &sys.clock, &sys.env)
    bar := board.bar("copy", files.len())
    for file in files {
        bar.note(file)
        bar.add()
    }
    bar.done()
}
```

| Function | Does |
|---|---|
| `progress.open(&to, &clock, &env, quiet = False)` | returns a `Progress` on an `io.Output` such as `sys.stderr`. `env` says which colors it takes. With `quiet` nothing is drawn |
| `progress.new(&to, &clock, colors, quiet, plain)` | the same on anything with `write` and `dimensions` |
| `bar(name, total, bytes = False)` | returns a `Bar` with share done, rate and time left. With `bytes` the numbers are sizes |
| `spinner(name)` | returns a `Bar` without a total |
| `print(text)` | writes a line that stays, above the bars |
| `clear()` | removes the bars until their next change, before you print by other means |
| `bar.add(more = 1)`, `bar.set(done)`, `bar.note(text)` | advance the bar, or show text behind it |
| `bar.tick()` | redraws, so a spinner moves. No thread does it for you |
| `bar.done()` | leaves a line with what was done and how long it took. A dropped `Bar` leaves none |

- All tasks can use it at once.
- Without a terminal, or when `TERM` is `dumb`, each bar prints a plain line every 10 s and one when done.
- The cursor is never hidden and sits below the bars, so after a panic or Ctrl-C the bars stay and the shell continues below.
- **`sys.stdout.print` to the same terminal breaks the picture.** Use `print`, or `clear` first.

## Example

```test
use std.ansi
use std.io
use std.terminal.progress
use std.time

// Counts on `sys.stderr`, a line above the bar for each name.
copy := (sys: &System, names: &List(str)) {
    board := progress.open(&sys.stderr, &sys.clock, &sys.env)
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

Several tasks can move one bar. Without a terminal, its plain lines are all it prints.

```
use std.io
use std.terminal.progress

main := (sys: System) -> Result((), io.Error) {
    board := progress.open(&sys.stderr, &sys.clock, &sys.env, quiet = True)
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
