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

While it is open nothing that is typed is shown, and Ctrl-C is a key like any other. The terminal is as before when nobody has the `Terminal` any more, and also when the program ends by a panic, by `exit`, or by a signal that it does not [catch](process.md). Only `kill -9` leaves it as it is: type `reset` then.

## std.layout
Tables, sizes and times for people, as wide as there is room.

`Table(columns)` has a `Column` for each heading: `Column("size", layout.Right)`. `push!(cells, depth = 0)` adds a `Row`, and one with a `depth` belongs to the row above it. A `Cell(text, role)` has a `Role` of [std.ansi](std.md#stdansi), which says its color. `print(&colors, width, heading = True)` gives the text. With the `width` of `sys.stdout.dimensions()` it fits into the terminal: a column without a text is left out, then the column with the highest `rank` goes, and one with 0 never does, and at last the widest text that may be cut is. `cut` is `Whole`, the default, `Middle`, `End`, or `Wrap` for a last column that goes on below itself.

| Function | Gives |
|---|---|
| `bytes(count)`, `duration(nanoseconds)`, `count(n)` | three digits and a unit: `4.42 MB`, `84.2 ms`, `184k` |
| `scaled(count, &units, by)` | the same in other units, each `by` times the one before |
| `bar(part, whole, room, colors = None)` | a share as a bar, down to an eighth of a cell. With `Some(&colors)` it is how far something is: a line of `room` cells, green as far as it got |
| `width(&text)` | how many cells a terminal needs for it: two for `語` and for emoji that are drawn as pictures, none for a mark on another letter |
| `shorten(&text, room, cut = End)` | the text in so many cells, with `…` for what is missing |
| `wrap(&text, room)` | its lines, broken between words |
