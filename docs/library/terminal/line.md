# std.terminal.line

A prompt where you can edit the text with shell keys, over several lines, with a history.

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

## Reading

`read!(&input, &output, prompt, more)` returns the text, or `None` at Ctrl-D. It is `io.Unsupported` where nobody types.

- `more` is shown before the lines after the first.
- Ctrl-C drops what is typed.
- `editor.past` is the history, so you can keep it in a file.

## The guide

| `Guide` has | |
|---|---|
| `paint(text)` | the text with [colors](ansi.md) |
| `is_whole(text)` | whether Enter ends the text or starts another line. Alt-Enter always starts one |
| `complete(text, at)` | what Tab offers, as `Choices(from, all)`: what can stand from there up to the cursor |

## Keys

Up goes to the last text in the history that starts like the current one. Ctrl with the arrows moves by words, and Ctrl-A, E, B, F, P, N, U, K, W, Y and L do what they do in a shell.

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
