# std.terminal

Read keys one by one and draw on the whole screen, for an editor, a menu or a game.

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

| Function | Returns |
|---|---|
| `terminal.open(&input, &output, screen = False)` | `Result(Terminal, io.Error)`. With `screen` it takes the whole screen, and what was there comes back at the end |
| `key!(timeout = None)` | `Result(Option(Press), io.Error)`, the next key, or `None` after that many nanoseconds |
| `terminal.move_to(column, row)` | `str` to print, to move there. Both count from 0 |
| `terminal.clear`, `terminal.clear_line`, `terminal.hide_cursor`, `terminal.show_cursor` | `str` to print, to empty the screen or the line, hide or show the cursor |
| `terminal.keep(&input, &output)` | `Option(Kept)`, how the terminal is now, which dropping it puts back. `None` without a terminal |

- `open` is `io.Unsupported` when one of the streams is no terminal, and `io.Busy` when it is already open.
- `key!` is `io.Closed` when nobody can type anymore.
- `sys.stdout.dimensions()` says how much room there is. Ask again before each picture, since a window can change.

## Keys

A `Press` has `key`, `ctrl`, `alt` and `shift`. `shift` is only reported for keys that are no character. The keys are:

- `Char(str)`, `Enter`, `Tab`, `Backspace`, `Escape`
- `Up`, `Down`, `Left`, `Right`, `Home`, `End`, `PageUp`, `PageDown`
- `Insert`, `Delete`, `Function(int)`
- `Paste(str)`, all that was pasted at once

## Restoring the terminal

While it is open, typed text is not shown, and Ctrl-C is a key like any other. The terminal is restored when the `Terminal` is dropped, and also when the program ends by a panic, `exit`, or a signal it does not [catch](../system/process.md). **Only `kill -9` leaves it as it is**: type `reset` then. Who starts a program that may be killed holds on to the terminal with `keep`, as `snacc run --watch` does.

## Example

```test
use std.io
use std.numbers
use std.process
use std.terminal
use std.time

// Draws a mark that the arrows move, until somebody types q.
play := (sys: &System) -> Result((), io.Error) {
    mut keys := terminal.open(&sys.stdin, &sys.stdout, screen = True)?
    mut at := 0
    while {
        width := sys.stdout.dimensions().map((it) { it.width }).or(80)
        sys.stdout.print("{terminal.clear}{terminal.hide_cursor}{terminal.move_to(at, 0)}@", end = "")
        Some(press) := keys.key!(timeout = Some(time.second))? else => continue
        press.key is {
            terminal.Left => at = numbers.max(at - 1, 0)
            terminal.Right => at = numbers.min(at + 1, width - 1)
            terminal.Char(c) and c == "q" => return Ok(())
            _ => ()
        }
    }
}
// Gives the terminal back as it was, even after a program that could not.
edit := (sys: &System, editor: &process.Program) -> Result(int, io.Error) {
    _kept := terminal.keep(&sys.stdin, &sys.stdout)
    editor.run(&[])
}
test "where to go on" {
    terminal.clear_line == "\r\x1B[K"
    terminal.move_to(4, 0) == "\x1B[1;5H"
    terminal.Press(terminal.Up, shift = True).key == terminal.Up
}
```
