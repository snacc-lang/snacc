# std.layout

Format tables, sizes and times for people, as wide as the room allows.

## Tables

`Table(columns)` takes a `Column` for each heading, such as `Column("size", layout.Right)`.

- `push(cells, depth = 0)` adds a `Row`. A row with a `depth` belongs to the row above it.
- A `Cell(text, role)` has a `Role` of [std.ansi](ansi.md), which sets its color.
- `print(&colors, width, heading = True)` returns the text.

To fit the `width` of `sys.stdout.dimensions()`, first columns without text go, then the column with the highest `rank`. A column of rank 0 never goes. After that, the widest text that may be cut is shortened.

| `cut` of a column | |
|---|---|
| `Whole` | never cut, the default |
| `Middle`, `End` | cut there |
| `Wrap` | the last column continues below itself, or below the whole row when there is too little room beside the others |

## Numbers and text

| Function | Returns |
|---|---|
| `bytes(count)`, `duration(nanoseconds)`, `count(n)` | rounded, mostly to three digits, and a unit: `4.43 MB`, `84.2 ms`, `184k` |
| `scaled(count, &units, by)` | the same in other units, each `by` times the one before |
| `bar(part, whole, room, colors = None)` | a share as a bar, to an eighth of a cell |
| `width(&text)` | the cells it takes in a terminal |
| `cluster(&text, at)` | `(end, cells)` of what is drawn as one from this byte on, as [`unicode.cluster`](../text/unicode.md) cuts a text |
| `pad(&text, room, side = Left)` | the text padded with blanks to `room` cells, behind it, or in front with `Right` |
| `shorten(&text, room, cut = End, mark = "…")` | the text in `room` cells, with the mark for what is missing |
| `wrap(&text, room)` | its lines, broken between words, or inside a word longer than a line. Blanks in front of a line stay where its first word fits behind them |

With `Some(&colors)`, `bar` shows progress instead: a line of `room` cells, green as far as it got. `width` counts two for `語` and for emoji drawn as pictures. It counts none for a mark that goes onto the letter before it, such as a vowel of Thai, and none for joiners and other characters that only steer the layout. A spacing mark, as in Devanagari, counts one. A joined emoji, a flag and a picture with a shade of skin count as one picture, and `shorten` and `wrap` never cut inside them.

With `colors.ascii`, which [`detect`](ansi.md) sets for a locale without UTF-8, tables cut with `...` and bars use `=`, `-` and `#`.

## Values

`pretty(&value, width = 80)` returns any value [as `str` shows it](../core.md#every-value-as-a-string) when that fits into `width` cells. If not, each field, item or entry goes on a line of its own, indented by four, and so on inside of it, as `snacc format` writes a program. A type with its own `str` stays as that says it, and a string stays on its line.

## Example

```test
use std.ansi
use std.layout
use std.lists

plain := ansi.Colors(False)

test "a table" {
    mut files := layout.Table([
        layout.Column("path", cut = layout.Middle)
        layout.Column("size", layout.Right)
        layout.Column("note", cut = layout.Wrap, rank = 1)
    ])
    files.push([
        layout.Cell("src/main.sn", ansi.Place)
        layout.Cell(layout.bytes(1_204))
        layout.Cell("the start")
    ])
    files.push([layout.Cell("a.sn"), layout.Cell("12 B"), layout.Cell("")], depth = 1)
    files.print(&plain) == "path            size  note\nsrc/main.sn  1.20 kB  the start\n  a.sn          12 B"
    // The note goes first, and then the middle of the path.
    files.print(&plain, Some(20), heading = False) == "src/main.sn  1.20 kB\n  a.sn          12 B"
    layout.Row([], 0) == layout.Row([], 0)
}
test "numbers for people" {
    layout.bytes(4_426_780) == "4.43 MB"
    layout.duration(84_200_000) == "84.2 ms" and layout.duration(90_040_000_000) == "1m30s"
    layout.count(184_300) == "184k"
    layout.scaled(2_048, &["B", "KiB"], 1024) == "2.00 KiB"
    layout.bar(1, 2, 4) == "██"
    layout.bar(1, 2, 4, Some(&plain)) == "━━━━"
    layout.bar(1, 2, 4, ascii = True) == "##"
}
test "a value over several lines" {
    order := (id = 7, items = ["tea", "rice"], paid = Some(True))
    layout.pretty(&order) == "(id = 7, items = [\"tea\", \"rice\"], paid = Some(True))"
    layout.pretty(&order, width = 30)
        == "(\n    id = 7\n    items = [\"tea\", \"rice\"]\n    paid = Some(True)\n)"
}
test "as wide as there is room" {
    layout.width("語a") == 3
    layout.cluster(&"👩\xE2\x80\x8D🔬!", 0) == (11, 2)
    layout.pad("語a", 5) == "語a  " and layout.pad("4 B", 5, layout.Right) == "  4 B"
    layout.shorten("a long remark", 7) == "a long…"
    layout.shorten("a long remark", 7, mark = "...") == "a lo..."
    layout.shorten("src/deep/main.sn", 11, layout.Middle) == "src/d…in.sn"
    layout.wrap("one two three", 7) == ["one two", "three"]
}
```
