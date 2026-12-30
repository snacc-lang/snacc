# std.terminal.line

```test
use std.ansi
use std.io
use std.lists
use std.strings
use std.terminal.line

// A prompt for commands that Tab completes.
commands := ["help", "history", "quit"]
prompt := (sys: &System) -> Result((), io.Error) {
    paint := ansi.Colors(True)
    guide := line.Guide(
        paint = (text) { { commands.has(text) => paint.green(text), text.copy() } }
        complete = (text, at) {
            line.Choices(0, commands.filter((one) { one.starts_with(&text.slice(0, at)) }))
        }
    )
    mut editor := line.Editor(guide, past = ["help"])
    while editor.read!(&sys.stdin, &sys.stdout, "> ", "| ")? is Some(text) {
        text == "quit" => return Ok(())
        sys.stdout.print("no {text}")
    }
    Ok(())
}
test "nobody types into a test" {
    mut plain := line.Editor()
    plain.past.len() == 0
}
```
