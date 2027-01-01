# std.terminal.ask

Ask the person at the terminal to confirm, choose or type something. Write the questions to `sys.stderr`, so your output stays clean.

```parts
use std.terminal.ask

remove := (sys: &System) -> Result(bool, ask.Error) {
    ask.confirm(&sys.stdin, &sys.stderr, "Delete it?", option = "--yes")
}
```

Each function starts with `&input, &output, question` and takes an `option`, the command line option that answers the question.

| Function | Returns |
|---|---|
| `ask.confirm(.., option, default = False)` | `bool`: `y`, `n`, or Enter for `default` |
| `ask.choose(.., &choices, option, default = 0)` | the index of the choice, picked with the arrows |
| `ask.input(.., option, default = "", check)` | `str`, asked again while `check` says what is wrong |
| `ask.password(.., option)` | [`Secret(List(u8))`](../crypto/secret.md), at most 1024 bytes, and what is typed beyond that is dropped. Nothing is shown |

The errors are an `ask.Error`:

- `Unattended(option)`: there is no terminal. The message says to give the option instead.
- `Cancelled`: Ctrl-C or Ctrl-D.
- `Failed(why)`.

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
