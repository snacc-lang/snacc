# std.ansi

`Colors(on)` has `bold`, `dim`, `underline`, `reverse`, `red`, `green`, `yellow`, `blue`, `magenta` and `cyan`, each `(text: str) -> str`. When it is off, the string stays as it is. `detect(&sys.env, sys.stdout.is_tty(), when)` gives one for what somebody asks for with `when: ansi.When`: `Always`, `Never`, or `Auto`, the default, which is on when a person looks or `FORCE_COLOR` is set, and off where `NO_COLOR` is. It sets `ascii` where `LC_ALL`, `LC_CTYPE` or `LANG` names no UTF-8, and `sign("✓", "ok")` then gives the second. `Status.new(&sys.stderr)` is a line at the bottom of a terminal: `draw!(text)` draws it again, `clear!()` takes it away before other lines are printed, and so does its end.

`paint(text, role)` gives what somebody reads the color of its `Role`: `Plain`, `Strong`, `Quiet`, `Name`, `Place`, `Good`, `Warning`, `Wrong`, `Heading`, `Amount`, a number with its unit, or `Prose`, with code in backticks. With `Colors(True, ansi.links(&sys.env, sys.stdout.is_tty(), sys.cwd()?))` a `Place` like `main.sn:3:9` can be clicked, and `ansi.link(text, url)` makes any text a link. Tables of these are in [std.layout](layout.md).

`sanitize(&text)` is for text from somewhere else: every control character but the ends of lines and tabs becomes one mark, like `␛`, so a terminal shows it and obeys nothing in it. With `one_line = True` the ends of lines and tabs become marks too, as in the name of a file, which can have both. `strip(&text)` takes the escape sequences out, such as colors and links, and leaves the words.

## Example

```test
use std.ansi
use std.testing

test "colors" {
    on := ansi.Colors(True)
    on.red("a") == "\x1B[31ma\x1B[39m"
    on.bold(on.green("a")) == "\x1B[1m\x1B[32ma\x1B[39m\x1B[22m"
    [on.dim(""), on.yellow(""), on.blue(""), on.cyan("")] == ["", "", "", ""]
    ansi.Colors(False).red("a") == "a"
}
test "roles" {
    on := ansi.Colors(True)
    on.paint("a", ansi.Wrong) == on.red("a")
    on.paint("a", ansi.Plain) == "a"
    on.reverse("a") == "\x1B[7ma\x1B[27m"
    on.sign("✓", "ok") == "✓"
    ansi.detect(&testing.env([("LANG", "C")]), True).sign("✓", "ok") == "ok"
}
test "bytes" {
    mut out: List(u8) = []
    for on in [True, False] {
        colors := ansi.Colors(on)
        colors.begin(&mut out, &ansi.Style(Some(ansi.Green), bold = True))
        out.push!('a')
        colors.reset(&mut out)
    }
    out == "\x1B[0m\x1B[1m\x1B[32ma\x1B[0ma".bytes()
    ansi.Red.code() == "31"
}
test "links" {
    ansi.link("here", "https://a.example") == "\x1B]8;;https://a.example\x1B\\here\x1B]8;;\x1B\\"
    env := testing.env([("TERM_PROGRAM", "vscode")])
    ansi.links(&env, True, "/me").map((it) { it.url("a.sn:3:9") })
        == Some(Some("vscode://file/me/a.sn:3:9"))
    ansi.links(&env, False, "/me") == None
    ansi.Colors(True).underline("a") == "\x1B[4ma\x1B[24m"
    ansi.Colors(True).magenta("a") == "\x1B[35ma\x1B[39m"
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
    mut status := ansi.Status.new(&out)
    status.draw!("1 of 2")?
    status.draw!("2 of 2")?
    status.clear!()?
    out.str().len() > 0
}
test "text from somewhere else" {
    ansi.sanitize("a\x1B[31mb") == "a\xE2\x90\x9B[31mb"
    ansi.sanitize("a\nb", one_line = True) == "a␊b"
    ansi.strip("a\x1B[31mb") == "ab"
}
test "gray" {
    ansi.Colors(True).gray("a") == "\x1B[90ma\x1B[39m"
}
```
