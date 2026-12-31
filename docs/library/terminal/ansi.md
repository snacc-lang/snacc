# std.ansi

Colors, styles and links for terminal output, turned off where nobody would see them.

## Colors

`Colors(on)` has `bold`, `dim`, `underline`, `reverse`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan` and `gray`, each `(text: str) -> str`. When it is off, the string stays as it is.

`detect(&sys.env, sys.stdout.is_tty(), when)` makes a `Colors` for what the user asks with `when: ansi.When`:

| `When` | Colors are |
|---|---|
| `Always` | on |
| `Never` | off |
| `Auto`, the default | on when a person is looking or `FORCE_COLOR` is set, off where `NO_COLOR` is |

`detect` also sets `ascii` when `LC_ALL`, `LC_CTYPE` or `LANG` names no UTF-8. `sign("✓", "ok")` then gives the second.

## Roles and links

`paint(text, role)` colors text by what it means. A `Role` is `Plain`, `Strong`, `Quiet`, `Name`, `Place`, `Good`, `Warning`, `Wrong`, `Heading`, `Amount` (a number with its unit) or `Prose` (with code in backticks). For tables of such cells see [std.layout](layout.md).

`ansi.link(text, url)` makes any text a link. With `Colors(True, ansi.links(&sys.env, sys.stdout.is_tty(), sys.cwd()?))`, a `Place` like `main.sn:3:9` can be clicked, and `linked(text, to)` makes any text open a place or an address.

## Writing bytes

In bytes that a program writes itself, `begin(&mut out, &style)` starts a style and `reset(&mut out)` ends it, both nothing when the colors are off. An `ansi.Style` has a `color`, an `Option(ansi.Color)`, and `bold`, `dim`, `underline` and `reverse`, and takes the place of the one before it.

## Status line

`Status.new(&sys.stderr)` is a line at the bottom of a terminal. `draw!(text)` redraws it. `clear!()` removes it before you print other lines, and so does dropping it.

## Text from elsewhere

`sanitize(&text)` makes untrusted text safe to show: every control character except line ends and tabs becomes a visible mark, like `␛`, so the terminal obeys nothing in it. With `one_line = True`, line ends and tabs become marks too, for file names, which can contain both. `strip(&text)` removes escape sequences such as colors and links and keeps the words.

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
    ansi.Colors(True).linked("here", "https://a.example") == "here"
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
