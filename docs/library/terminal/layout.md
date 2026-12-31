# std.layout

Tables, sizes and times for people, as wide as there is room.

`Table(columns)` has a `Column` for each heading: `Column("size", layout.Right)`. `push!(cells, depth = 0)` adds a `Row`, and one with a `depth` belongs to the row above it. A `Cell(text, role)` has a `Role` of [std.ansi](ansi.md), which says its color. `print(&colors, width, heading = True)` gives the text. To fit the `width` of `sys.stdout.dimensions()`, columns go in this order: first a column without text, then the column with the highest `rank`. A column with rank 0 never goes. Last, the widest text that may be cut is shortened. `cut` is `Whole`, the default, `Middle`, `End`, or `Wrap` for a last column that goes on below itself, and below its whole row when there is too little room beside the others.

| Function | Gives |
|---|---|
| `bytes(count)`, `duration(nanoseconds)`, `count(n)` | three digits, rounded, and a unit: `4.43 MB`, `84.2 ms`, `184k` |
| `scaled(count, &units, by)` | the same in other units, each `by` times the one before |
| `bar(part, whole, room, colors = None)` | a share as a bar, down to an eighth of a cell. With `Some(&colors)` it is how far something is: a line of `room` cells, green as far as it got |
| `width(&text)` | how many cells a terminal needs for it: two for `語` and for emoji that are drawn as pictures, none for a mark on another letter |
| `pad(&text, room, side = Left)` | the text with blanks up to so many cells, behind it or with `Right` in front |
| `shorten(&text, room, cut = End, mark = "…")` | the text in so many cells, with the mark for what is missing |
| `wrap(&text, room)` | its lines, broken between words, and in one that is longer than a line |

With `colors.ascii`, which [`detect`](ansi.md) sets for a locale that is not UTF-8, tables cut with `...` and bars are made of `=`, `-` and `#`.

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
    files.push!([
        layout.Cell("src/main.sn", ansi.Place)
        layout.Cell(layout.bytes(1_204))
        layout.Cell("the start")
    ])
    files.push!([layout.Cell("a.sn"), layout.Cell("12 B"), layout.Cell("")], depth = 1)
    files.print(&plain) == "path            size  note\nsrc/main.sn  1.20 kB  the start\n  a.sn          12 B"
    // The note goes first, and then the middle of the path.
    files.print(&plain, Some(20), heading = False) == "src/main.sn  1.20 kB\n  a.sn          12 B"
    layout.Row([], 0) == layout.Row([], 0)
}
test "numbers for people" {
    layout.bytes(4_426_780) == "4.43 MB"
    layout.duration(84_200_000) == "84.2 ms"
    layout.count(184_300) == "184k"
    layout.scaled(2_048, &["B", "KiB"], 1024) == "2.00 KiB"
    layout.bar(1, 2, 4) == "██"
    layout.bar(1, 2, 4, Some(&plain)) == "━━━━"
    layout.bar(1, 2, 4, ascii = True) == "##"
}
test "as wide as there is room" {
    layout.width("語a") == 3
    layout.pad("語a", 5) == "語a  " and layout.pad("4 B", 5, layout.Right) == "  4 B"
    layout.shorten("a long remark", 7) == "a long…"
    layout.shorten("a long remark", 7, mark = "...") == "a lo..."
    layout.shorten("src/deep/main.sn", 11, layout.Middle) == "src/d…in.sn"
    layout.wrap("one two three", 7) == ["one two", "three"]
}
```
