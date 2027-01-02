# std.tasks

Runs many things at once that spend their time waiting, such as connections or downloads. For heavy computation, use [std.parallel](parallel.md). You get it as `sys.tasks`, part of `System`, because which task finishes first depends on the outside world.

Complete programs are in [examples/tasks.md](examples/tasks.md).

## sys.tasks
`over(&items, count, work)` runs `work` on `count` items at once and is a loop over the results, each as soon as it is ready. `from` does the same for anything with `next`, such as a `net.Listener`.

`together(&items, work)` gives one task to each item and starts none before all exist. Tasks that wait for each other need it: with `over` they can wait for ever. For parts that do different things, `together(&[make, take], (part) { part() })` runs a function each.

`within(time, () { .. })` gives one time to all that a function does, and `finish(time, () { .. })` lets it come to an end [when the task is stopped](#stopping).

`shared`, `queue`, `semaphore` and `pool` make what tasks share, described below. `snacc doc tasks` lists all of it, with what each does.

```parts
use std.io
use std.net
use std.tasks

answer := (stream: Result(net.Stream, io.Error)) -> Result((), io.Error) {
    one := stream?
    one.write(&one.read(4096)?)
}
serve := (all: &tasks.Tasks, door: net.Listener) -> Result((), io.Error) {
    for done in all.from(door, 64, (stream) { answer(stream) }) { done? }
    Ok(())
}
```

The loop ends when all tasks are done. **Leaving it early stops the other tasks and waits for them.**

## Stopping
- In a stopped task, every wait returns `io.Stopped`, this one and all later ones: on streams, listeners, clocks, programs, their pipes and stdin.
- A program that the task ran is ended.
- Files, stdout and stderr are not cut off, since a half-written output would be worse.
- `within` stops its function, and the loops in it, in the same way when the time is over. What the function gives is lost then, and the error is `io.TimedOut`. Work that never waits goes on, and one that ends without having been cut off counts, even if it is late.
- In `finish` nothing is stopped before its own time is over, also in a task that is stopped already. So a goodbye or a rollback belongs in there. Whoever left the loop waits for it.
- A loop is stopped together with the task that takes its results. Before the first result, it is stopped with the task that created it.

## Limits and failures
- When as many results are waiting as there are tasks, no new item starts until the loop takes one.
- A panic in a task ends the program.
- Tasks that write to the same stream interleave their output.
- `count` is an upper limit, and below 1 it panics. If the system gives fewer threads, fewer items run at once. With none, the loop runs one item after the other itself, each when you ask for its result, so an item that waits for a later one waits for ever. A thread freed by one loop goes to another that is short.
- Windows asks the console something for each new thread of a program that has one. That takes 0.2 ms, but 80 ms when other programs keep all cores busy. Later loops get the threads that are there already.
- `together` needs all its threads, so it returns an `io.Error` that says why it couldn't get them.
- Under a memory limit, thread stacks together use half of what `main`'s stack leaves.

## Memory
A thread keeps what it frees, since it usually needs it again. When it waits for longer than 5 seconds, other threads can have that memory, and about a second later the system gets what none of them needs. So a server is small again after a burst of requests. Tasks get no huge pages, so each takes little more than it touches: 10,000 that each hold 16 KiB take about 250 MB.

The first requests after such a pause are slower, because the system has to supply the memory again. `sys.tasks.trim_after(Some(time.minute))` waits longer, and `sys.tasks.trim_after(None)` keeps everything. A program with only one thread always keeps its memory, and so does a thread that waits in a `read` of a terminal or a file.

## tasks.Shared
A value that only one task at a time can change. Tasks capture a `&` of it, as of anything around them.

`change` lends the value to a function as `&mut`, once no other task holds it, and `when` waits for a condition first. `get` gives a copy.

The task that makes a change checks the conditions of the waiting `when` calls. It wakes those that have waited the longest of the ones that can go on: a few, and more with each that does go on. So a change that lets one go on does not wake all who wait.

```parts
use std.io
use std.tasks

enter := (room: &tasks.Shared(int), most: int) -> Result((), io.Error) { room.when((inside) { inside < most }, (inside) { inside += 1 }) }
leave := (room: &tasks.Shared(int)) { room.change((inside) { inside -= 1 }) }
```

- Neither the value nor a function's result may hold a reference.
- A task that waits in `change` can't be stopped, so keep it short. Turns are not in order, but at least about every half millisecond the one that waits longest is next.
- A `timeout` counts while another task has the value, too. `Some(0)` asks once: it waits for a change that is being made, but for no other one.
- Conditions that capture nothing, such as `(free) { free > 0 }`, are asked once for all tasks that wait with the same one. One that captures something is asked for each task, so thousands of those make a change slow.
- When every task and `main` wait for each other without a `timeout`, and nothing else can end that, the program panics and shows where they wait. A program that also waits for a time, a file, a socket, another program or a signal, or that is inside of a C function, goes on waiting.
- Tasks that each hold one value and wait for the other's panic, with the call stacks of all of them. So does changing a value inside its own change.
- Inside a change, starting a loop over tasks, ending one, waiting in `when` on another value, waiting for a full or empty queue or a semaphore, or reading the same value with `get` panics, since other tasks may need what you hold. What gives `timeout = Some(0)` does not wait.

## tasks.Semaphore
Lets at most `most` tasks run a part of their work at once, even across several loops. `most` below 1 panics. For a single loop, the `count` of `over` already does that.

`acquire` waits for a free permit, which is returned when the `Permit` is dropped.

For a rate per second with bursts, use [`http.Rate`](../network/site.md) and its `rate.wait()`.

## tasks.Queue
Passes items from producer tasks to consumer tasks, first in first out. It holds at most `most` items, so fast producers wait. `most` below 1 panics.

`push` waits for room and `pop` for the next item. A `push` that fails gives the item back: its error is a `tasks.Refused` with `item` and `why`, an `io.Error`. `close` ends it: what is inside can still be taken, and then `pop` gives `None`.

```parts
use std.io
use std.tasks

work := (jobs: &tasks.Queue(str)) -> Result((), io.Error) {
    while jobs.pop()? is Some(job) { check(&job)? }
    Ok(())
}
check := (_job: &str) -> Result((), io.Error) { Ok(()) }
```

- A queue has one owner. To keep queues in a list or a map, wrap each: `Rc(sys.tasks.queue(8))`.
- With `timeout = Some(0)` nothing waits: a full queue returns `io.TimedOut` at once.
- After a `push` that failed, `Err(tasks.Refused(item, _))` takes the item out. In a function whose error is `io.Error`, write `jobs.push(job).map_err((it) { it.why })?`.
- Items hold no references.
- You can't wait on several queues. Use one queue whose items say what they are.
- The last producer has to close it, or the consumers wait for more.

## tasks.Pool
For work that creates more work, such as walking a directory tree. The pool knows it is done when nothing is left and no task is busy with an item that could add more, so you don't close it.

Each task calls `pool.worker()` to get its own worker:

`push` adds work, and `next` takes an item and marks the one before as done. It waits while others are busy, and gives `None` when all is done.

```parts
use std.io
use std.tasks

sizes := (all: &tasks.Tasks) -> int {
    pool := all.pool([40])
    mut sum := 0
    for part in all.over(&[1, 2, 3, 4], 4, (_) { halve(&pool).or(0) }) { sum += part }
    sum
}
halve := (pool: &tasks.Pool(int)) -> Result(int, io.Error) {
    mut hand := pool.worker()
    mut done := 0
    while hand.next()? is Some(size) {
        if size > 3 { hand.push(size / 2), hand.push(size - size / 2) } else { done += size }
    }
    Ok(done)
}
```

- A task continues with the first item that it added, and others take the rest, newest first. This walks a tree depth first and keeps the backlog small.
- Items that a worker hasn't taken when it goes away stay for the others.

## In a test
`testing.tasks(seed)` gives a `Schedule`. Its `tasks` run one at a time, in an order that the seed picks, and its `clock` only moves when all of them are waiting. The same seed gives the same order, so loop over seeds to try many orders.

- Tasks switch only where one starts, ends, waits, sleeps on this clock or changes a shared value.
- If all tasks are waiting and none can ever wake, it panics with the call stacks of all of them.
- A task waiting on the system, such as a socket or `sys.clock`, holds up all the others.
