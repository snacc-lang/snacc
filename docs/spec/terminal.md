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
| `dimensions()` | `Option((int, int))`, columns and rows now. Ask again before each picture, since a window changes |
| `terminal.place(column, row)` | `str` to print to go on there, both from 0 |
| `terminal.clear`, `terminal.hidden`, `terminal.shown` | `str` to print for an empty screen, and to hide or show the cursor |

A `Press` has a `key`, and `ctrl`, `alt` and `shift`. The keys are `Char(str)`, `Enter`, `Tab`, `Backspace`, `Escape`, `Up`, `Down`, `Left`, `Right`, `Home`, `End`, `PageUp`, `PageDown`, `Insert`, `Delete`, `Function(int)` and `Paste(str)`, all that was pasted at once. `shift` is only said for keys that are no character.

While it is open nothing that is typed is shown, and Ctrl-C is a key like any other. The terminal is as before when nobody has the `Terminal` any more, and also when the program ends by a panic, by `exit`, or by a signal that it does not [catch](process.md). Only `kill -9` leaves it as it is: type `reset` then.
