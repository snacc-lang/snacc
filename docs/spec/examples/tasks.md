# std.tasks

`sys.tasks` works on many items at once, for work that waits. A result comes as soon as it is there.

```
use std.io
use std.tasks
use std.time

// Gives numbers without an end, where a list would have one.
Numbers := (at: int) {
    next! := (&var self) -> Option(int) { self.at += 1, Some(self.at) }
}
_first := (all: &tasks.Tasks) -> Option(int) {
    // Leaving the loop stops those that still run.
    for n in all.from(Numbers(0), 4, (n: int) { n * n }) { if n > 50 { return Some(n) } }
    None
}

main := (sys: System) -> Result((), io.Error) {
    began := sys.clock.steady()
    var sum := 0
    for n in sys.tasks.over(&[1, 2, 3, 4], 4, (n) { _ = sys.clock.sleep(200 * time.millisecond), n * 10 }) { sum += n }
    sys.stdout.print("{sum}, one after the other: {sys.clock.steady() - began >= 800 * time.millisecond}\n")
    sys.stdout.print("{_first(&sys.tasks) is Some(_)}, stopped: {sys.tasks.stopped()}\n")
    // What several tasks change.
    count := sys.tasks.shared(0)
    for _ in sys.tasks.over(&[1, 2, 3], 3, (n) { count.change((all) { all += n }) }) { }
    waiting := sys.tasks.shared(["a"])
    waiting.change_with("b", (all, word) { all.push!(word) })
    sys.stdout.print("{count.get()} {waiting.when((all) { all.len() == 2 }, (all) { all.pop!() })?}\n")
    Ok(())
}
```
```output
100, one after the other: False
True, stopped: False
6 Some("b")
```
