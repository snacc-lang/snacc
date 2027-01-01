# std.terminal

Read keys and the mouse one by one and draw on the whole screen, for an editor, a menu or a game.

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
| `terminal.open(&input, &output, screen = False, mouse = False)` | `Result(Terminal, io.Error)`. With `screen` it takes the whole screen, and what was there comes back at the end. With `mouse` it reports the mouse |
| `key!(timeout = None)` | `Result(Option(Press), io.Error)`, the next key, or `None` after that many nanoseconds |
| `next!(timeout = None)` | `Result(Option(Event), io.Error)`, the next key, report of the mouse or new size |
| `terminal.move_to(column, row)` | `str` to print, to move there. Both count from 0 |
| `terminal.clear`, `terminal.clear_line`, `terminal.hide_cursor`, `terminal.show_cursor` | `str` to print, to empty the screen or the line, hide or show the cursor |
| `terminal.keep(&input, &output)` | `Option(Kept)`, how the terminal is now, which dropping it puts back. `None` without a terminal |

[`terminal.raw`](raw.md) hands the terminal over to another program.

- `open` is `io.Unsupported` when one of the streams is no terminal, and `io.Busy` when it is already open.
- `key!` and `next!` are `io.Closed` when nobody can type anymore.
- `sys.stdout.dimensions()` says how much room there is. A program that waits in `next!` is told when that changes.

## Keys

A `Press` has `key`, `ctrl`, `alt` and `shift`. `shift` is only reported for keys that are no character. The keys are:

- `Char(str)`, `Enter`, `Tab`, `Backspace`, `Escape`
- `Up`, `Down`, `Left`, `Right`, `Home`, `End`, `PageUp`, `PageDown`
- `Insert`, `Delete`, `Function(int)`
- `Paste(str)`, all that was pasted at once

A lone `Escape` is told apart from the keys that begin with the same byte by what follows within 50 ms. A shorter `timeout` is fine: the key comes from a later call.

## Events

`next!` gives one of these. `key!` is for a program that wants keys alone: it passes over the mouse and leaves a new size for `next!`.

- `Typed(Press)`
- `Mouse(Pointer)`, only with `mouse = True`
- `Resized(width, height)`, the size of the window now. Several changes in a row can come as one

A `Pointer` has the column `x` and row `y`, both from 0, `act`, `ctrl`, `alt` and `shift`. An `act` is `Click(button)`, `Release(button)`, `Drag(button)`, `WheelUp` or `WheelDown`, and a button is `Primary`, `Middle` or `Secondary`. Moves without a button are not reported.

While the mouse is reported, the terminal does not mark text with it. Most terminals still do with Shift held.

On Windows a change of the height alone can go unreported by the old console without `screen`.

## Restoring the terminal

While it is open, typed text is not shown, and Ctrl-C is a key like any other. The terminal is restored, mouse and screen included, when the `Terminal` is dropped, and also when the program ends by a panic, `exit`, or a signal it does not [catch](../system/signals.md). **Only `kill -9` leaves it as it is**: type `reset` then. Who starts a program that may be killed holds on to the terminal with `keep`, as `snacc run --watch` does.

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
