# std.paths.ignore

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
