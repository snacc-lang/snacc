# std.terminal.ask

Questions on a terminal. Ask on `sys.stderr`, so that the output stays free.

```parts
use std.terminal.ask

remove := (sys: &System) -> Result(bool, ask.Error) {
    ask.confirm(&sys.stdin, &sys.stderr, "Delete it?", option = "--yes")
}
```

| Function, each also takes `&input, &output, question` first and `option` | Gives |
|---|---|
| `ask.confirm(.., option, default = False)` | `bool`: `y`, `n`, or Enter for `default` |
| `ask.choose(input, output, question, &choices, option, default = 0)` | the place of one, moved to with the arrows |
| `ask.input(.., option, default = "", check)` | `str`, asked again while `check` says what is wrong |
| `ask.password(.., option)` | [`Secret(List(u8))`](../crypto/secret.md). Nothing is shown, at most 1024 bytes |

Every error is an `ask.Error`: `Unattended(option)` where there is no terminal, which says to give the option instead, `Cancelled` at Ctrl-C or Ctrl-D, and `Failed(why)`.

## Example

```test
use std.io
use std.secret
use std.terminal.ask

greet := (sys: &System) -> Result((), ask.Error) {
    (input, output) := (&sys.stdin, &sys.stderr)
    name := ask.input(input, output, "Name?", "--name", check = (it) {
        { it == "" => Some("a name is needed"), None }
    })?
    color := ask.choose(input, output, "Color?", &["red", "green"], "--color")?
    key := ask.password(input, output, "Password:", "--password-file")?
    if ask.confirm(input, output, "Go on?", "--yes", default = True)? {
        sys.stdout.print("{name} {color} {key.reveal().len()}")
    }
    Ok(())
}
test "an error names the option" {
    why := ask.Unattended("--yes")
    why.str().len() > 0
}
```
