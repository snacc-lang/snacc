# std.ansi

```test
use std.ansi
use std.testing

test "colors" {
    on := ansi.Colors(True)
    on.red("a") == "\x1B[31ma\x1B[39m"
    on.bold(on.green("a")) == "\x1B[1m\x1B[32ma\x1B[39m\x1B[22m"
    [on.dim(""), on.yellow(""), on.blue(""), on.cyan("")] == ["", "", "", ""]
    ansi.Colors(False).red("a") == "a"
    ansi.Colors(False).bar(1, 2, 4) == "━━━━"
}
test "when to use them" {
    env := testing.env([])
    ansi.detect(&env, True).on
    not ansi.detect(&env, False).on
    ansi.detect(&env, False, ansi.Always).on
    not ansi.detect(&testing.env([("NO_COLOR", "1")]), True).on
}
test "a line that is drawn over" {
    out := testing.output()
    var status := ansi.Status.new(&out)
    status.draw!("1 of 2")?
    status.draw!("2 of 2")?
    status.clear!()?
    out.str().len() > 0
}
test "text from somewhere else" { ansi.sanitize("a\x1B[31mb") == "a\xE2\x90\x9B[31mb" }
```
