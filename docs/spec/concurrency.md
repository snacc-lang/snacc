# Concurrency

## std.parallel
Work on all cores. The result is that of one core.

| Function | Gives |
|---|---|
| `map(&items, (item) { .. })` | `List(R)`, the result of each item, in their order |
| `map_or(&items, (item, stop) { .. }, () { .. })` | the same. An item can call `stop.now()`: once the items in front of it are done, the last function runs and ends the program |
| `extend(&mut out, &items, (item) { count }, (item, i) { .. })` | nothing. Adds so many results of each item to `out`, in their order. A count below 0 panics |
| `each(&mut items, (item) { .. })` | nothing. The function gets a `&mut` of each item |
| `both(() { .. }, () { .. })` | `(A, B)`, the results of two functions |

- The functions and the items may hold nothing that has a `drop!`, no `any` and no function that is only known when the program runs. So no order of the calls can be seen, and no capability is needed.
- When several items panic, the first one is told, with the calls that led to it.
- It needs more memory than one core does, and how deep calls can go differs a little from item to item.
- A call costs up to 30 microseconds, so less work than that is faster on one core.

```
use std.parallel

sizes := (texts: &List(str)) -> List(int) { parallel.map(texts, (text) { text.len() }) }
```

## sys.tasks
Work that waits for the world, many at once. It comes from `System`, since what is done first depends on the outside.

| Function | Gives |
|---|---|
| `over(&items, count, (item) { .. })` | a loop over the results, each when it is there. The function gets a `&` of each item, `count` at once |
| `from(source, count, (item) { .. })` | the same for anything with `next!`, like a `net.Listener`. The function gets the item itself, which holds no references |
| `together(&items, (item) { .. })` | `Result` of such a loop, with one task for each item. None begins before all are there. For tasks that need each other |
| `shared(value)` | a `Shared(T)`, for what several tasks change |
| `queue(most)` | a `Queue(T)`, for what some tasks make and others take |
| `pool(items)` | a `Pool(T)`, for work that leads to more work |
| `stopped()` | `bool`, whether the loop around this task was left. For long work that never waits |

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

- The loop ends when all is done. **Leaving it early stops the rest and waits for it.**
- In a task that is stopped, every wait gives the error `io.Stopped`, and so does each one after it: for a stream, a listener, a clock, a program, its pipes and stdin. A program that it ran is ended. Files, stdout and stderr are not cut off, since half of what is written would be worse.
- A loop is stopped with the task that takes its results, and before the first one with the task that made it.
- When as many results wait as there are tasks, no new item is taken until the loop takes one.
- A panic in a task ends the program. Several tasks that write to one stream mix what they write.
- `count` is a limit. When the system gives fewer threads, fewer items are worked on at once, and without any the loop does each item itself when its result is asked for. A thread that another loop leaves goes to one that lacks some. `together` needs all of its threads and gives an `io.Error` instead, which says why there was no more. Where memory is limited, the stacks of all threads take half of what that of `main` leaves. `count` below 1 panics.

## tasks.Shared
A value that one task at a time can change. Tasks get a `&` of it, like of anything around them.

| Method | Gives |
|---|---|
| `change((held) { .. })` | what the function gives, which gets a `&mut` of the value once nobody else has it |
| `change_with(item, (held, item) { .. })` | the same, with something that moves in |
| `when((held) { yes }, (held) { .. }, timeout = None)` | `Result(R, io.Error)`: waits until the first function says yes, then does what `change` does. The task that makes a change asks the first function, and wakes only those that can go on. The error is `io.TimedOut` or `io.Stopped` |
| `when_with(item, (held) { yes }, (held, item) { .. }, timeout = None)` | the same, with something that moves in, and that is gone after an error |
| `get()` | a copy |

```parts
use std.io
use std.tasks

enter := (room: &tasks.Shared(int), most: int) -> Result((), io.Error) { room.when((inside) { inside < most }, (inside) { inside += 1 }) }
leave := (room: &tasks.Shared(int)) { room.change((inside) { inside -= 1 }) }
```

- Neither the value nor what a function gives may hold a reference.
- A task that waits for its turn is not stopped: `change` is meant to be short.
- Tasks that hold a value each and wait for that of the other panic, and the calls of all of them are shown. So does a change of a value inside of its own change.
- Inside of a change there is no loop over tasks, no end of one and no `when` of another value: all panic, since others may need what is held.
- Nobody notices when a `when` waits for something that never happens.

## tasks.Semaphore
At most `most` tasks at once at a part of their work, also over several loops. `for` over `sys.tasks.over(items, n, ..)` bounds one loop by itself and needs none.

| Method | Gives |
|---|---|
| `tasks.Semaphore.new(most)` | a `Semaphore`. `most` below 1 panics |
| `acquire(timeout = None)` | `Result(Permit, io.Error)`: waits for a free one, which comes back when the `Permit` is dropped. The error is `io.TimedOut` or `io.Stopped` |

So many in each second, with a burst, is [`http.Rate`](site.md): `rate.wait()` waits for its turn.

## tasks.Queue
Things on their way from some tasks to others, in the order in which they came. It holds `most` at most, so whoever makes them faster than they are taken has to wait. `most` below 1 panics.

| Method | Gives |
|---|---|
| `push(item, timeout = None)` | `Result((), io.Error)`; waits for room. The error is `io.Closed` after `close()`, `io.TimedOut` or `io.Stopped`, and `item` is gone then |
| `pop(timeout = None)` | `Result(Option(T), io.Error)`; waits for the next one. `None` when it is closed and all are taken |
| `close()` | nothing. No more are added, and those in it can still be taken |
| `len()` | `int`, how many are in it now |

```parts
use std.io
use std.tasks

work := (jobs: &tasks.Queue(str)) -> Result((), io.Error) {
    while jobs.pop()? is Some(job) { check(&job)? }
    Ok(())
}
check := (_job: &str) -> Result((), io.Error) { Ok(()) }
```

- With `timeout = Some(0)` nobody waits: a full queue is `io.TimedOut` at once.
- An item holds no references.
- Whoever waits for several queues has one instead, whose items say what they are.
- Nobody notices when nobody closes it: whoever makes the last item does.

## tasks.Pool
Work that leads to more work, as the directories of a tree do. It is done when none is left and no task is busy with one that could add some, which nobody has to say.

Each task asks for `pool.worker()`, a hand of its own:

| Method | Gives |
|---|---|
| `push!(item)` | nothing. Adds work, which is handed out with the next `next!` |
| `next!()` | `Result(Option(T), io.Error)`; the next one, and says that the one before is done. Waits while others are busy. `None` when all is done. The error is `io.Stopped` |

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
    while hand.next!()? is Some(size) {
        if size > 3 { hand.push!(size / 2), hand.push!(size - size / 2) } else { done += size }
    }
    Ok(done)
}
```

- A task goes on with the first that it added, and the others get the rest, the newest first. So a tree is walked down, and little waits at a time.
- What a task did not take when its worker goes stays for the others.

## In a test
`testing.tasks(seed)` gives a `Schedule`: its `tasks` run one at a time, in an order that the seed picks, and its `clock` only moves when all of them wait. The same seed gives the same order each time, and a loop over seeds tries many.

- Another task can go on where one starts, ends, waits, sleeps by this clock or changes a shared value, and nowhere else.
- When every task waits and none can end that, it panics and shows the calls of all of them.
- What waits for the system, like a socket or `sys.clock`, holds up the others.
