# std.diff

`lines(&old, &new)` is a `List(Edit)` with the fewest lines to remove and add: `Same(line)`, `Removed(line)` and `Added(line)`. `print(&old, &new, colors, around = 3)` shows them behind `-` and `+`, with that many lines around each change and `...` for the rest.

In bytes that a program writes itself, `begin(&mut out, &style)` starts a style and `reset(&mut out)` ends it, both nothing when the colors are off. An `ansi.Style` has a `color`, an `Option(ansi.Color)`, and `bold`, `dim`, `underline` and `reverse`, and takes the place of the one before it.

## Example

```test
use std.diff

test "two texts" {
    diff.lines("a\nb", "a\nc") == [diff.Same("a"), diff.Removed("b"), diff.Added("c")]
    diff.print("a\nb", "a\nc") == "  a\n- b\n+ c"
    diff.print("1\n2\n3", "1\n2\nx", around = 0) == "...\n- 3\n+ x"
}
```
