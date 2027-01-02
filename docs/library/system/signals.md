# Signals to this program

Part of [`std.process`](process.md). `sys.signals` is the right to wait for a signal that would otherwise end your program, such as Ctrl-C.

| Function | Returns |
|---|---|
| `sys.signals.catch(&[process.Interrupt, process.Terminate])` | `Result(Caught, io.Error)`. From then on these do not end the program |
| `caught.wait(timeout = None)` | `Result(process.Signal, io.Error)`, the next one in the order they came |

`wait` returns `io.TimedOut` after the timeout, or `io.Stopped` in a [task](../concurrency/tasks.md) that is stopped. `Some(0)` asks whether one is there.

```parts
use std.io
use std.net
use std.process
use std.tasks

Part := Serves | Ends
// Answers until it is asked to end, and then finishes what it began.
serve := (all: &tasks.Tasks, door: &net.Listener, caught: &process.Caught, answer: (net.Stream) -> ()) -> Result((), io.Error) {
    for _ in all.together(&[Serves, Ends], (part) {
        part is {
            Serves => { while door.accept() is Ok(stream) { answer(stream) } }
            Ends => { _ = caught.wait() }
        }
    })? { break }
    Ok(())
}
```

- When the `Caught` is dropped, its signals act as before. A signal that came but was not asked for is lost.
- Each signal goes to one place: a second `catch` of it is `io.Busy`.
- `Kill` cannot be caught and is `io.Unsupported`.
- Programs you start do not inherit it. A terminal sends Ctrl-C to [foreground](process.md#time-and-groups) children too.
- On Windows `Interrupt` is Ctrl-C and Ctrl-Break. `Terminate` is a closed window, a logoff or a shutdown, and Windows ends the program itself some seconds after it. The others are `io.Unsupported`.
