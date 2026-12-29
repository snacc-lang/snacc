# std.paths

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
test "patterns" {
    paths.matches("src/a/b.sn", "src/**/*.sn")
    paths.matches("b1.sn", "b?.sn")
    not paths.matches("src/b.sn", "*.sn")
}
```
