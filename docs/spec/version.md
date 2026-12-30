# Versions

Versions as [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) has them, and requirements on them.

```parts
use std.version

fits := (text: &str) -> Result(bool, version.Error) {
    wanted := version.Requirement.parse(">=1.2, <2")?
    Ok(wanted.matches(&version.parse(text)?))
}
```

`version.parse(text)` gives a `Result(version.Version, version.Error)`: `major`, `minor`, `patch`, and `pre` and `build`, each a `str`. `v1.2` is no version.

`<` and `==` compare precedence: a pre-release goes in front of its release, and `build` does not count.

## Requirements
`version.Requirement.parse(text)` reads comparators with commas between them, all of which have to hold, and `matches(&version)` says whether they do.

| Comparator | Holds for |
|---|---|
| `=1.2.3`, `>1.2.3`, `>=1.2.3`, `<1.2.3`, `<=1.2.3` | what it says |
| `^1.2.3` | from there, with the same leftmost number that is not 0: below 2.0.0. `^0.2.3` is below 0.3.0 |
| `~1.2.3` | from there, with the same minor version: below 1.3.0 |

The last numbers can be left out, and then stand for all that begin so: `=1.2` is any 1.2, `>1.2` begins at 1.3.0 and `<=1.2` ends below it. Where an end is left out like this, or made by `^` or `~`, the pre-releases of that version are out too: `^1` takes no `2.0.0-beta`, also when a comparator names one. There is no comparator without a sign, since tools disagree about what it means. A pre-release fits only where a comparator names a pre-release of the same three numbers.
