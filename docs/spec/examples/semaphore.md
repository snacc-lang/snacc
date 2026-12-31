# tasks.Semaphore

```
use std.io
use std.tasks
use std.time

main := (sys: System) -> Result((), io.Error) {
    // Two at a time, of six that are all started.
    gate := tasks.Semaphore.new(2)
    inside := sys.tasks.shared((0, 0))
    for _ in sys.tasks.over(&[1, 2, 3, 4, 5, 6], 6, (n) {
        _permit := gate.acquire()
        inside.change((it) {
            (now, most) := it.copy()
            it = (now + 1, { now + 1 > most => now + 1, most })
        })
        _ = sys.clock.sleep(20 * time.millisecond)
        inside.change((it) {
            (now, most) := it.copy()
            it = (now - 1, most)
        })
        n
    }) { }
    sys.stdout.print("{inside.get()}")
    Ok(())
}
```
```output
(0, 2)
```
