# std.paths.glob and std.paths.ignore

Match paths against globs such as `src/**/*.sn`, or against the rules of a `.gitignore`. A pattern is prepared once and matched in one pass over the path, whatever the pattern is. Both look only at the string.

```parts
use std.paths.glob
use std.paths.ignore

wanted := (path: &str, rules: &ignore.Rules) -> Result(bool, glob.Error) {
    sources := glob.Glob.parse("src/**/*.{sn,md}")?
    Ok(sources.matches(path) and not rules.ignores(path, False))
}
```

## std.paths.glob

`glob.Glob.parse(pattern)` returns a `Result(glob.Glob, glob.Error)`. `matches(path)` says whether the whole path fits. With `caseless = True`, ASCII letters match in either case.

| In a pattern | Stands for |
|---|---|
| `*` | any run of characters in one part of the path |
| `?` | one character of a part |
| `[a-z]`, `[!a-z]`, `[[:digit:]]` | one character of these, or not of these |
| `**` as a whole part | any number of parts: `a/**/b` also matches `a/b`, and `a/**` what is inside of `a` |
| `{a,b}` | either of them, which can contain `/` and other patterns |
| `\x` | `x` itself |

In braces, `**` is a whole part only where the braces are one. A pattern has at most 4096 bytes. On Windows `\` also separates parts of a path, and in a pattern it is still the escape.

## std.paths.ignore

`ignore.Rules.parse(text)` reads the text of a `.gitignore` as git does: `!`, comments, a `/` at the end for directories, a `/` at the start or in the middle for a fixed place, `**`. Paths are relative to the directory of the file. There is no `{a,b}`, `?` matches one byte, and in a range that goes backwards, like `[z-a]`, the first character counts.

For patterns written like such rules that are not for git, `parse(text, braces = True)` adds `{a,b}`, and `caseless = True` matches ASCII letters in either case.

| Function | Returns |
|---|---|
| `find(path, is_dir)` | `Option(&ignore.Rule)`, the last rule that applies to this entry itself |
| `ignores(path, is_dir)` | `bool`: the entry or a directory above it is ignored |
| `len()` | `int`, the number of rules |
| `skipped()` | the lines that are no pattern, each with its `line` and `error`. They ignore nothing |

- A `Rule` has `line`, `text`, `negated`, `dirs`, `anchored`, and `matches(path, is_dir)`. `negated` says that it brings the entry back.
- Nothing below an ignored directory can be brought back.
- A walk over a tree skips what is ignored. So it calls `find` for each entry, with the rules of the deepest directory first.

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
