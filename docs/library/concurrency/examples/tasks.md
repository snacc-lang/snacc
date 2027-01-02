# std.tasks

A program that uses most of [std.tasks](../tasks.md): loops over items and over an endless source, a shared value, a queue and a pool.

```
use std.io
use std.tasks
use std.time

// Gives numbers without an end, where a list would have one.
Numbers := (at: int) {
    next := (&mut self) -> Option(int) { self.at += 1, Some(self.at) }
}
first := (all: &tasks.Tasks) -> Option(int) {
    // Leaving the loop stops those that still run.
    for n in all.from(Numbers(0), 4, (n: int) { n * n }) { if n > 50 { return Some(n) } }
    None
}

main := (sys: System) -> Result((), io.Error) {
    // Threads that wait keep their memory for a minute.
    sys.tasks.trim_after(Some(time.minute))
    // Each waits for all four, so all of them have to be there.
    here := sys.tasks.shared(0)
    mut sum := 0
    for n in sys.tasks.together(&[1, 2, 3, 4], (n) {
        here.change((all) { all += 1 })
        here.when((all) { all == 4 }, (_all) { n * 10 }, timeout = Some(time.minute)).or(0)
    })? { sum += n }
    sys.stdout.print("{sum}")
    sys.stdout.print("{first(&sys.tasks) is Some(_)}, stopped: {sys.tasks.stopped()}")
    // A millisecond for all of it, and then a minute for the goodbye.
    done := sys.tasks.within(time.millisecond, () {
        _ = sys.clock.sleep(time.hour)
        bye := sys.tasks.finish(time.minute, () { sys.clock.sleep(time.millisecond) })
        sys.stdout.print("bye: {bye}")
    })
    sys.stdout.print("{done}")
    // What several tasks change.
    count := sys.tasks.shared(0)
    for _ in sys.tasks.over(&[1, 2, 3], 3, (n) { count.change((all) { all += n }) }) { }
    waiting := sys.tasks.shared(["a"])
    waiting.change_with("b", (all, word) { all.push(word) })
    sys.stdout.print("{count.get()} {waiting.when((all) { all.len() == 2 }, (all) { all.pop() })?}")
    waiting.when_with("c", (all) { all.len() < 2 }, (all, word) { all.push(word) })?
    // What some make and others take, 2 at once.
    words: tasks.Queue(str) = sys.tasks.queue(2)
    sys.stdout.print("{words.len()}")
    for taken in sys.tasks.together(&[True, False], (makes) -> int {
        mut taken := 0
        if makes { for word in ["a", "b", "c", "d"] { words.push(word).expect("open") }, words.close() }
        else { while words.pop().expect("in time") is Some(_) { taken += 1 } }
        taken
    })? { if taken > 0 { sys.stdout.print("{taken}") } }
    // Work that leads to more: 5 is 2 and 3, and so on down to 1.
    pool := sys.tasks.pool([5])
    mut ones := 0
    for found in sys.tasks.over(&[1, 2], 2, (_) -> int {
        mut hand := pool.worker()
        mut found := 0
        while hand.next().expect("in time") is Some(n) {
            if n == 1 { found += 1 } else { hand.push(n / 2), hand.push(n - n / 2) }
        }
        found
    }) { ones += found }
    sys.stdout.print("{ones}")
    Ok(())
}
```
```output
100
True, stopped: False
bye: Ok(Ok(()))
Err(tasks: timed out)
6 Some("b")
0
4
5
```

## std.tasks.semaphore

A [semaphore](../tasks.md#taskssemaphore) lets two of six tasks in at a time:

```
use std.io
use std.tasks
use std.time

main := (sys: System) -> Result((), io.Error) {
    // Two at a time, of six that are all started.
    gate := sys.tasks.semaphore(2)
    inside := sys.tasks.shared((0, 0))
    for _ in sys.tasks.together(&[1, 2, 3, 4, 5, 6], (n) {
        _permit := gate.acquire()
        inside.change((it) {
            (now, most) := it.copy()
            it = (now + 1, { now + 1 > most => now + 1, most })
        })
        // The first one waits for the second, and both stay a moment in which a third would show.
        _ = inside.when((it) { (_, most) := it.copy(), most == 2 }, (_it) { }, timeout = Some(time.minute))
        _ = sys.clock.sleep(20 * time.millisecond)
        inside.change((it) {
            (now, most) := it.copy()
            it = (now - 1, most)
        })
        n
    })? { }
    sys.stdout.print("{inside.get()}")
    Ok(())
}
```
```output
(0, 2)
```
