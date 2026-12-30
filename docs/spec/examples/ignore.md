# std.paths.ignore

```test
use std.paths.ignore

test "the rules of a .gitignore" {
    rules := ignore.Rules.parse("target/\n*.o\n!keep.o\n[z\n")
    rules.ignores("target/debug/a", False) and rules.ignores("src/a.o", False)
    not rules.ignores("keep.o", False)
    rules.find("keep.o", False) is Some(rule) and rule.negated and rule.matches("keep.o", False)
    rules.skipped().len() == 1
}
```
