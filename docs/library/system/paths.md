# std.paths

Split, join and compare paths as strings. Nothing here touches the disk, so use [`sys.fs`](fs.md) to see what is there, and [std.paths.glob and std.paths.ignore](glob.md) for patterns.

| Function | For `"a/b.sn"` |
|---|---|
| `dir(path)`, `name(path)` | `"a"`, `"b.sn"` |
| `ext(path)`, `stem(path)` | `"sn"`, `"b"` |
| `without_ext(path)`, `with_ext(path, "c")` | `"a/b"`, `"a/b.c"` |
| `parts(path)` | `["a", "b.sn"]`. An absolute path starts with `"/"` |
| `join(base, path)` | `path` seen from the directory `base` |
| `relative(from, to)` | `Option(str)`, the way from a directory to a path: `"../c"` from `"a/b"` to `"a/c"` |
| `normalize(path)` | the path without `.`, `..` and empty parts |
| `is_absolute(path)`, `escapes(path)` | `bool`: whether it starts at a root, and whether it leaves the directory it starts in |

Dots in front of a name hide a file and begin no extension: `.profile`, `..a` and `...` have none.

`without_ext` and `with_ext` keep a path that names no file, like `"a/"` or `".."`. A separator in the new extension panics.

On Windows a drive alone, as in `C:a`, is a prefix and no root. So `name` gives `a`, `join("C:", "f")` is `C:f`, and it is not absolute, although it `escapes`.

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
