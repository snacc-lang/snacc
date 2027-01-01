# A terminal for another program

`std.terminal` also hands the terminal of your program over to another one, as `ssh` does: what somebody types goes there, and what comes from there is shown. The other one is a program on a [terminal of its own](../system/process.md#at-a-terminal), or whatever a connection leads to.

| Function | Returns |
|---|---|
| `terminal.raw(&input, &output)` | `Result(Raw, io.Error)`. Errors are those of [`terminal.open`](terminal.md) |
| `own.relay(&peer, &tasks, resized, quit = None)` | `Result(Relayed, io.Error)`, once it is over |
| `own.next!(timeout = None)` | `Result(Option(Input), io.Error)`, what is typed next, for a relay of your own. `None` after that many nanoseconds |

The terminal is yours again when the `Raw` is dropped, and [whenever your program ends](terminal.md#restoring-the-terminal). If the other program left the mouse reported or the cursor hidden, that is undone too.

## The relay

`peer` is anything with `read` and `write`, such as a `process.Stream`, a `net.Stream`, or a channel of your own.

- **Nothing is changed on the way**, and Ctrl-C goes to the other side. Nothing shows what is typed either: that is for the other side to do. One without a terminal, such as a plain service, is better talked with in lines, by `io.copy`.
- `resized` gets the size of the window, once at the start and then whenever it changes. Without a use for it write `(_) { Ok(()) }`.
- `quit` is the byte that ends the relay from this side: 29 is Ctrl-]. **Without it, only the other side can end it.**
- An error of either side ends it. A stream from `net.Host.connect` has a timeout of 30 s, which is over when nobody says anything: call `stream.set_timeout()` first.

| `Relayed` | Means |
|---|---|
| `Ended` | the other side has ended, and all that it said was shown |
| `Quit(rest, sent)` | somebody typed `quit`. `rest` came right behind it. `sent` is `False` when the other side did not take all that was typed before it, for which it has a second |

A side that reads nothing does not keep `quit` from working.

## By hand

`next!` gives `Bytes(List(u8))` as they were typed, or `Size(width, height)` when the window has another size, for a program that looks at the bytes first. It does not know keys: [`terminal.open`](terminal.md) does.

```parts
use std.io
use std.lists
use std.terminal

// Passes on what is typed up to Ctrl-B, which begins a command of this program.
typed := (own: &mut terminal.Raw, pane: &io.Writer) -> Result((), io.Error) {
    while own.next!()? is Some(input) {
        input is {
            terminal.Bytes(all) => {
                Some(at) := all.find((c) { c == 2 }) else => { pane.write(&all)?, continue }
                return pane.write(&all.slice(0, at))
            }
            terminal.Size(_, _) => ()
        }
    }
    Ok(())
}
```

## std.terminal

```test
use std.io
use std.process
use std.terminal
use std.time

// A shell in this terminal, until it ends or somebody types Ctrl-].
visit := (sys: &System, shell: &process.Program) -> Result(int, io.Error) {
    mut inner := shell.terminal(&[])?
    ended := {
        own := terminal.raw(&sys.stdin, &sys.stdout)?
        own.relay(&inner, &sys.tasks, (size) { inner.resize(size) }, quit = Some(29))?
    }
    ended is terminal.Ended => inner.status!()
    inner.stop!(time.second)
}
test "how it ends" {
    terminal.Relayed.Quit([], True) != terminal.Ended
}
```
