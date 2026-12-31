# std.paths

| Function | Of `"a/b.sn"` |
|---|---|
| `dir(path)`, `name(path)` | `"a"`, `"b.sn"` |
| `ext(path)`, `stem(path)` | `"sn"`, `"b"` |
| `without_ext(path)`, `with_ext(path, "c")` | `"a/b"`, `"a/b.c"`. What names no file, like `"a/"` and `".."`, stays. A separator in the new extension panics |
| `parts(path)` | `["a", "b.sn"]`. An absolute one starts with `"/"` |
| `join(base, path)` | the path seen from the directory `base` |
| `relative(from, to)` | `Option(str)`, the way from a directory to a path: `"../c"` from `"a/b"` to `"a/c"` |
| `normalize(path)` | the same path without `.`, `..` and empty parts |
| `is_absolute(path)`, `escapes(path)` | `bool`; whether it begins at a root, and whether it leaves the directory it starts in |

On Windows a drive alone, as in `C:a`, is a prefix and no root: `name` gives `a`, `join("C:", "f")` is `C:f`, and it is not absolute, although it `escapes`. All of them only look at the string of a path. `sys.fs` knows what is there. Patterns over paths and the rules of `.gitignore`: [std.paths.glob and std.paths.ignore](glob.md).

## Example

```test
use std.paths

test "the parts of a path" {
    paths.dir("a/b.sn") == "a"
    paths.name("a/b.sn") == "b.sn"
    paths.stem("a/b.sn") == "b"
    paths.ext("a/b.tar.gz") == "gz"
    paths.ext(".profile") == ""
    paths.parts("/a/b.sn") == ["/", "a", "b.sn"]
}
test "another extension" {
    paths.with_ext("a/b.sn", "c") == "a/b.c"
    paths.without_ext("a/b.sn") == "a/b"
}
test "one path seen from another" {
    paths.join("a/b", "c") == "a/b/c"
    paths.join("a/b", "/c") == "/c"
    paths.relative("a/b", "a/c") == Some("../c")
    paths.normalize("a/./b//../c") == "a/c"
}
test "where a path leads" {
    paths.is_absolute("/a")
    paths.escapes("a/../../b")
    not paths.escapes("a/../b")
}
```
