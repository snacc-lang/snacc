# Layout

`snacc format` gives your code one layout. It rewrites every `.sn` file below a directory, changing only spaces and line ends. `snacc format main.sn` takes one file, and `-` reads stdin and writes stdout.

| Option | Does |
|---|---|
| `--check` | names the files that would change, writes nothing, exits with 1 if there are any |
| `--diff` | like `--check`, but shows what would change |
| `--set width=80` | changes a setting for this run |
| `--as sub/a.sn` | with `-`: the file the input belongs to, so its package settings apply |

## Lines

A line has at most 100 characters. What fits stays on one line. What does not is opened, with one item per line and no commas, since a line end separates too.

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

- **A bracket you open yourself stays open.** Put a line end after `(` or `[`, or between two lines of a block, and they are not joined again. Remove it and it becomes one line, if it fits.
- Blocks open first, then parameters, conditions and call chains. When one branch of an `if` opens, all do.
- `and`, `or` and other operators begin a line, and `|` ends one. A line ends after a `-`, since a line beginning with it is a new statement.
- Conditions before a block are indented two levels, to set them apart from its body.
- In a chain the first call stays with its receiver, and each further call gets its own line.
- A list of short values such as numbers fills its lines. Where you end a line, it ends.
- At most one empty line stays between two lines, none after an opening bracket or before a closing one.
- A `pub(..)` that says who sees the file stays in its first line, however long, with what is beside it.
- Where a value after `@` could be read as an attribute of the next line, the comma stays.
- Modules after `use` are sorted, within groups separated by empty lines.
- Comments behind lines that follow each other at one depth stand in one column, two spaces behind the longest line. A blank line, a line with only a comment or a line without one ends the run, and so does a line that the column would push past `comments`.
- A comment without room two spaces behind its line goes above it.
- A long comment is refilled with the lines of its paragraph. A line that is indented or starts with a digit or `-` stands alone.
- A single word that is too long, such as a string, stays as it is.

## Turning it off

What is between these two comments is not touched:

```
// format off
identity := [1, 0,
             0, 1]
// format on
```

Without the second one it holds to the end of the file, and inside a block that is an error. Both have to be in the same brackets.

## Settings

Put them in `package.sn`. They apply to all files of that package, and a package without them has the defaults, even inside another.

```
use std.package

format := package.Format(width = 80, indent = 2)
```

| Setting | Default | |
|---|---|---|
| `width` | 100 | longest line |
| `indent` | 4 | spaces per level, or 0 for a tab, which counts as 4 |
| `comments` | 100 | longest line with a comment, or 0 for no limit, and no comment is moved or refilled |

Your editor formats through [`snacc lsp`](editors.md), changing only lines that differ.
