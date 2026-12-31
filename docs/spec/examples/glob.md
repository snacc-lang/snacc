# std.paths.glob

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
