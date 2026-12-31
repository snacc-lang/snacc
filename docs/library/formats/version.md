# std.version

Parses and compares versions of [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html), and checks them against requirements like `>=1.2, <2`.

```parts
use std.version

fits := (text: &str) -> Result(bool, version.Error) {
    wanted := version.Requirement.parse(">=1.2, <2")?
    Ok(wanted.matches(&version.parse(text)?))
}
```

`version.parse(text)` returns a `Result(version.Version, version.Error)` with `major`, `minor`, `patch`, and the strings `pre` and `build`. `v1.2` is not a version.

`<` and `==` compare precedence: a pre-release comes before its release, and `build` is ignored.

## Requirements
`version.Requirement.parse(text)` reads comparators separated by commas, and `matches(&version)` says whether all of them hold.

| Comparator | Holds for |
|---|---|
| `=1.2.3`, `>1.2.3`, `>=1.2.3`, `<1.2.3`, `<=1.2.3` | what it says |
| `^1.2.3` | from 1.2.3 up to, not including, the next change of the leftmost nonzero number: below 2.0.0. `^0.2.3` is below 0.3.0 |
| `~1.2.3` | from 1.2.3 within the same minor version: below 1.3.0 |

- There is no comparator without an operator, since tools disagree on what it means.
- You can leave out the last numbers, which then match anything: `=1.2` is any 1.2, `>1.2` starts at 1.3.0 and `<=1.2` includes all of 1.2.
- A pre-release fits only when a comparator names a pre-release with the same three numbers.
- An upper bound made by leaving numbers out, or by `^` or `~`, also excludes its pre-releases: `^1` never takes `2.0.0-beta`, even if a comparator names it.

## Example

```test
use std.version

test "versions and their order" {
    Ok(old) := version.parse("1.2.0-rc.1+linux") else => panic("it is one")
    Ok(new) := version.parse("1.2.0") else => panic("it is one")
    old < new and old.str() == "1.2.0-rc.1+linux" and (old.minor, old.pre) == (2, "rc.1")
}
test "requirements" {
    Ok(wanted) := version.Requirement.parse(">=1.2, <2") else => panic("it is one")
    Ok(found) := version.parse("1.4.0") else => panic("it is one")
    wanted.matches(&found) and wanted.str() == ">=1.2, <2"
}
test "what is wrong" {
    version.parse("v1") is Err(error) and error.str() == "at 0: expected a number, found `v`"
}
```
