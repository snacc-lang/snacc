# std.terminal.editing

A text that somebody types, and what each key does to it, with the keys of a shell. It draws nothing: [std.terminal.line](line.md) is a prompt made with it, and a field of your own can be another.

```test
use std.terminal
use std.terminal.editing

test "a field" {
    mut field := editing.Editing([])
    for press in [terminal.Press(terminal.Char("h")), terminal.Press(terminal.Char("i"))] {
        _ = field.press!(&press, (_) { True })
    }
    action := field.press!(&terminal.Press(terminal.Enter), (_) { True })
    action == editing.Enters and field.text == "hi" and field.at == 2
}
test "places in a text" {
    mut field := editing.Editing.open(&["before"], "")
    field.insert!("one\ntwo 🇨🇭")
    field.remove!(0, 4)
    text := &field.text
    editing.first(text, field.at) == 0 and editing.last(text, 0) == text.len()
    editing.before(text, text.len()) == 4 and editing.behind(text, 4) == text.len()
}
```

## The text

| `Editing` has | |
|---|---|
| `text` | what is typed |
| `at` | where the next character goes, in bytes |
| `past` | the texts before, which Up and Down walk |
| `Editing.open(&past, cut)` | one for the next text, with what was cut before |
| `press!(&press, is_whole)` | does what the key asks and returns an `Action`. `is_whole` says whether Enter ends the text or begins another line |
| `insert!(&text)`, `remove!(from, to)` | change it yourself |

## Actions

| `Action` | Then you |
|---|---|
| `Goes` | draw it again |
| `Enters` | take the `text` |
| `Drops` | forget it, after Ctrl-C |
| `Ends` | stop, after Ctrl-D in an empty text |
| `Completes` | offer completions, after Tab |
| `Clears` | empty the screen, after Ctrl-L |

A key that you give another meaning, you handle before `press!`.

## Places

`before(&text, at)` and `behind(&text, at)` are where the character in front of a place begins and where the one behind it ends, with its marks, and a flag or a joined emoji as one. `first(&text, at)` and `last(&text, at)` are the ends of its line.
