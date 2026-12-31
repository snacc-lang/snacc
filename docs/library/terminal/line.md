# std.terminal.line

A prompt whose text can be changed with the keys of a shell, over several lines, with a history.

```parts
use std.io
use std.strings
use std.terminal.line

ask := (sys: &System) -> Result((), io.Error) {
    mut editor := line.Editor(line.Guide(is_whole = (text) { text.ends_with(";") }))
    while editor.read!(&sys.stdin, &sys.stdout, "> ", "| ")? is Some(text) {
        sys.stdout.print(text)
    }
    Ok(())
}
```

`read!(&input, &output, prompt, more)` gives `None` at Ctrl-D, and `io.Unsupported` where nobody types. `more` stands in front of the lines after the first. Ctrl-C drops what is typed. `past` is the history, for keeping it in a file.

| `Guide` has | |
|---|---|
| `paint(text)` | the text with [colors](ansi.md) |
| `is_whole(text)` | whether Enter ends it, or begins another line. Alt-Enter always begins one |
| `complete(text, at)` | what Tab offers, as `Choices(from, all)`: what can stand from there up to the cursor |

Up goes to the last text that begins like the one that is there. Ctrl and the arrows go by words, and Ctrl-A, E, B, F, P, N, U, K, W, Y and L do what they do in a shell.

## Example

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
