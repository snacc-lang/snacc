# std.terminal.progress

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
