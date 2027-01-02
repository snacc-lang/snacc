# std.diff

Compares two texts line by line, for when you want to show what changed.

| Function | Gives |
|---|---|
| `lines(&old, &new)` | `List(Edit)`, with the fewest lines removed and added. An `Edit` is `Same(line)`, `Removed(line)` or `Added(line)` |
| `print(&old, &new, colors, around = 3)` | `str`, with `-` and `+` in front of changed lines, `around` lines of context, and `...` for what is left out |

Line ends are not compared: a last line with and without one is the same, and so are `\n` and `\r\n`.

`colors` is an [`ansi.Colors`](../terminal/ansi.md) and is off by default.

## Example

```test
use std.diff

test "two texts" {
    diff.lines("a\nb", "a\nc") == [diff.Same("a"), diff.Removed("b"), diff.Added("c")]
    diff.print("a\nb", "a\nc") == "  a\n- b\n+ c"
    diff.print("1\n2\n3", "1\n2\nx", around = 0) == "...\n- 3\n+ x"
}
```
