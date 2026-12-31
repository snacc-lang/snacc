# std.unicode

Properties of code points: the general category, the script and simple case folding, plus sets of ranges. You want it when the ASCII tests of [std.strings](strings.md) are not enough.

| Function | Gives |
|---|---|
| `category(code: int)` | the general `Category`. An unassigned code point is `Cn` |
| `script(code: int)` | the long name of the script, such as `Greek`, or `Unknown` |
| `fold(code: int)` | the simple case folding |
| `orbit(code: int)` | every code point that folds the same, `code` included |
| `ranges(name: &str)` | `Option(List(Range))` of a category, script or property, by its short or long name |
| `merged(all)` | the ranges sorted, without overlaps |
| `caseless(&all)` | the ranges plus every other case of their code points |
| `within(&all, code)` | whether the code point is in one of the ranges |

A `Range` has `first` and `last`, both included. `unicode.version` is the version of the Unicode Character Database that the tables come from. `release/unicode.sn` generates them.

## Example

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
