# Layout

`snacc format` writes every `.sn` file below a directory again, with the same words and other spaces and line ends. `snacc format main.sn` takes one file, and `-` takes the input and writes to the output.

| Option | Does |
|---|---|
| `--check` | names the files that would change, writes nothing, and ends with 1 when there are any |
| `--diff` | shows what would change, and is else like `--check` |
| `--set width=80` | changes a setting for this run |
| `--as sub/a.sn` | with `-`: the file that the input belongs to, so that the settings of its package count |

## Lines
A line has at most 100 characters. What fits stays on one line, and what does not is opened: each item gets a line of its own, without commas, since the end of a line separates as well.

```
page := (title: str, width: int) -> str { "{title} {width}" }

report := (
    title: str
    lines: List(str)
    width: int
    is_short: bool
    mark: Option(str)
) -> Result(str, str) {
    Ok(page(title, width))
}
```

- **A bracket that you open yourself stays open.** Put the end of a line behind `(` or `[`, or between two lines of a block, and nothing joins it again. Take that line end away and it is one line, if there is room.
- Blocks are opened first, then parameters, then conditions, then chains of calls. When one way of an `if` is opened, all are.
- `and`, `or` and other operators begin a line, and `|` ends one. Behind a `-` a line ends, since one that begins with it is a new statement.
- Conditions in front of a block stand two levels deeper, so that they do not look like what is in it.
- In a chain the first call stays with what it is called on, and each other has a line.
- A list of short values such as numbers fills its lines. Where you end one, it ends.
- At most one empty line stays between two lines, and none behind an opening bracket or in front of a closing one.
- The `pub(..)` that says who sees a file stays in its first line, however long, with what
  stands beside it.
- Where a value behind an `@` could be read as an attribute of the next line, the comma stays.
- The modules after `use` are put in order, as far as no empty line stands between them.
- A comment that is too long is filled again with the lines of its paragraph. A line that is set in, or begins with a digit or `-`, is one of its own.
- A single word that is too long, such as a string, stays as it is.

What stands between these two comments is not touched:
```
// format off
identity := [1, 0,
             0, 1]
// format on
```
Without the second one that holds up to the end of the file. Both have to stand in the same brackets.

## Settings
They stand in `package.sn` and count for all files of that package. A package without them has the defaults, also inside of another.
```
use std.package

format := package.Format(width = 80, indent = 2)
```

| Setting | Default | |
|---|---|---|
| `width` | 100 | the longest line |
| `indent` | 4 | spaces for each level, or 0 for a tab, which counts as 4 |
| `comments` | 100 | the longest line with a comment, or 0 to leave comments alone |

## In an editor
`snacc lsp` lays out a file or what is selected, and changes only the lines that differ. See [editors](../editors.md).
