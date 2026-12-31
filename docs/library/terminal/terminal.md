# std.terminal

Keys one by one, and the whole screen: for an editor, a menu or a game.

```parts
use std.io
use std.terminal

ask := (sys: &System) -> Result(bool, io.Error) {
    mut keys := terminal.open(&sys.stdin, &sys.stdout)?
    sys.stdout.print("Delete it? y/n")
    Some(press) := keys.key!()? else => return Ok(False)
    Ok(press.key == terminal.Char("y"))
}
```

| Function | Gives |
|---|---|
| `terminal.open(&input, &output, screen = False)` | `Result(Terminal, io.Error)`. With `screen` it takes all of it, and what was there comes back at the end. `io.Unsupported` when one of them is no terminal, `io.Busy` when it is open already |
| `key!(within = None)` | `Result(Option(Press), io.Error)`, the next key, or `None` after so many nanoseconds. `io.Closed` when nobody can type any more |
| `terminal.place(column, row)` | `str` to print to go on there, both from 0 |
| `terminal.clear`, `terminal.hidden`, `terminal.shown` | `str` to print for an empty screen, and to hide or show the cursor |

`sys.stdout.dimensions()` says how much room there is. Ask again before each picture, since a window changes.

A `Press` has a `key`, and `ctrl`, `alt` and `shift`. The keys are `Char(str)`, `Enter`, `Tab`, `Backspace`, `Escape`, `Up`, `Down`, `Left`, `Right`, `Home`, `End`, `PageUp`, `PageDown`, `Insert`, `Delete`, `Function(int)` and `Paste(str)`, all that was pasted at once. `shift` is only said for keys that are no character.

While it is open nothing that is typed is shown, and Ctrl-C is a key like any other. The terminal is as before when nobody has the `Terminal` any more, and also when the program ends by a panic, by `exit`, or by a signal that it does not [catch](../system/process.md). Only `kill -9` leaves it as it is: type `reset` then.

## Example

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
