# std.terminal.ask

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
