# std.layout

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
