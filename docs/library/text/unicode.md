# std.unicode

Programs are in [examples/unicode.md](#example).

| Function | Gives |
|---|---|
| `category(code: int)`, `script(code: int)` | the general `Category`, and the long name of the script |
| `fold(code: int)`, `orbit(code: int)` | the simple case folding, and every code point that folds the same |
| `ranges(name: &str)` | `Option(List(Range))` of a category, a script or a property, by either name |
| `merged(all)`, `caseless(&all)` | ranges in order and without overlap, and with every case of each |
| `within(&all, code)` | whether one of them is in the ranges |

`unicode.version` names the files of unicode.org that the tables are made of, by
`release/unicode.sn`.

## Example

The general category, the script and the simple case folding of each code point, from the Unicode
Character Database of the version that `unicode.version` names.

```test
use std.unicode

test "what a code point is" {
    unicode.category('a') == .Ll
    unicode.script(0x3B1) == "Greek"
    unicode.version != ""
}

test "the cases" {
    unicode.fold('A') == int('a')
    unicode.orbit('k') == [int('K'), int('k'), 0x212A]
    unicode.caseless(&[unicode.Range(int('s'), int('s'))]).len() == 3
}

test "sets of code points" {
    Some(greek) := unicode.ranges("Greek") else => panic("there is Greek")
    unicode.within(&greek, 0x3B1)
    unicode.merged([unicode.Range(5, 9), unicode.Range(1, 4)]) == [unicode.Range(1, 9)]
    unicode.ranges("Klingon") is None
}
```
