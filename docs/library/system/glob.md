# std.paths.glob and std.paths.ignore

Patterns over paths, prepared once and matched in one pass over the path, whatever the pattern is. They look at the string only.

```parts
use std.paths.glob
use std.paths.ignore

wanted := (path: &str, rules: &ignore.Rules) -> Result(bool, glob.Error) {
    sources := glob.Glob.parse("src/**/*.{sn,md}")?
    Ok(sources.matches(path) and not rules.ignores(path, False))
}
```

## std.paths.glob
`glob.Glob.parse(pattern)` gives a `Result(glob.Glob, glob.Error)`, and `matches(path)` says whether the whole path fits. With `caseless = True` the letters of ASCII fit in either case.

| In a pattern | Stands for |
|---|---|
| `*` | any row of characters of one part |
| `?` | one character of a part |
| `[a-z]`, `[!a-z]`, `[[:digit:]]` | one character of these, or not of these |
| `**` as a whole part | any number of parts: `a/**/b` also takes `a/b`, and `a/**` what is inside of `a`. In braces it is a whole part only where the braces are one |
| `{a,b}` | either of them, which can have `/` and other patterns in them |
| `\x` | `x` itself |

A pattern has at most 4096 bytes. On Windows `\` separates the parts of a path too, and in a pattern it is still the escape.

## std.paths.ignore
`ignore.Rules.parse(text)` reads the text of a `.gitignore` as git does: `!`, comments, a `/` at the end for directories, a `/` at the start or in the middle for a place, `**`. Paths are seen from the directory of the file. There are no `{a,b}`, `?` is one byte, and of a range that goes backwards, like `[z-a]`, the first character counts.

For patterns that are written like such rules but are none of git, `parse(text, braces = True)` has `{a,b}`, and `caseless = True` takes the letters of ASCII in either case.

| Function | Gives |
|---|---|
| `find(path, is_dir)` | `Option(&ignore.Rule)`, the last rule that speaks of this entry itself. `negated` says that it brings it back |
| `ignores(path, is_dir)` | `bool`: by itself, or by a directory on the way, below which nothing is brought back |
| `len()` | `int`, how many lines are rules |
| `skipped()` | the lines that are no pattern, each with its `line` and `error`. They ignore nothing |

A walk over a tree does not go into what is ignored, so it asks `find` for each entry, the rules of the deepest directory first. A `Rule` has `line`, `text`, `negated`, `dirs`, `anchored`, and `matches(path, is_dir)`.

## Example

```test
use std.paths.glob

test "a pattern is prepared once" {
    Ok(sources) := glob.Glob.parse("src/**/*.\{sn,md\}") else => panic("it is one")
    sources.matches("src/a/b.sn") and sources.matches("src/b.md")
    not sources.matches("b.sn")
}
test "letters in either case" {
    glob.Glob.parse("*.jpg", caseless = True) is Ok(images) and images.matches("A.JPG")
}
test "what is no pattern" {
    glob.Glob.parse("[a") is Err(error) and error.str() == "at 2: expected `]`, found the end"
}
```

## std.paths.ignore in use

```test
use std.paths.ignore

test "the rules of a .gitignore" {
    rules := ignore.Rules.parse("target/\n*.o\n!keep.o\n[z\n")
    rules.ignores("target/debug/a", False) and rules.ignores("src/a.o", False)
    not rules.ignores("keep.o", False)
    rules.find("keep.o", False) is Some(rule) and rule.negated and rule.matches("keep.o", False)
    rules.len() == 3 and rules.skipped().len() == 1
}
test "patterns that are written like such rules" {
    wanted := ignore.Rules.parse("/src/*.\{c,h\}\n!old/", braces = True, caseless = True)
    wanted.find("src/A.H", False) is Some(_) and wanted.find("lib/src/a.h", False) is None
}
```
