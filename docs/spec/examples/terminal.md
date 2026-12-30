# std.terminal

```test
use std.io
use std.numbers
use std.terminal
use std.time

// Draws a mark that the arrows move, until somebody types q.
play := (sys: &System) -> Result((), io.Error) {
    mut keys := terminal.open(&sys.stdin, &sys.stdout, screen = True)?
    mut at := 0
    while {
        width := sys.stdout.dimensions().map((it) { it.width }).or(80)
        sys.stdout.print("{terminal.clear}{terminal.hidden}{terminal.place(at, 0)}@", end = "")
        Some(press) := keys.key!(within = Some(time.second))? else => continue
        press.key is {
            terminal.Left => at = numbers.max(at - 1, 0)
            terminal.Right => at = numbers.min(at + 1, width - 1)
            terminal.Char(c) and c == "q" => return Ok(())
            _ => ()
        }
    }
}
test "where to go on" {
    terminal.place(4, 0) == "\x1B[1;5H"
    terminal.Press(terminal.Up, shift = True).key == terminal.Up
}
```
