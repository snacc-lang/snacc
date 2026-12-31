# Concurrency

Two tools: `std.parallel` for work that computes, `sys.tasks` for work that waits. Details in [concurrency](../library/concurrency/tasks.md).

## Work on all cores
The result is the same as on one core, in the same order. A function that runs this way can change nothing outside of itself.

```
use std.lists
use std.parallel

prime := (n: int) -> bool {
    mut d := 2
    while d * d <= n {
        if n % d == 0 { return False }
        d += 1
    }
    n > 1
}

main := (sys: System) {
    numbers := List.generate(20_000, (i) { i })
    found := parallel.map(&numbers, (n) { prime(n) })
    sys.stdout.print("{found.count((yes) { yes })} primes")
}
```
```output
2262 primes
```

A call costs up to 30 microseconds, so tiny amounts of work are faster in a plain loop.

## Many slow things at once
`sys.tasks.over` runs a given number at a time and hands each result to the loop as soon as it is there. Leaving the loop stops the rest.

```
use std.tasks
use std.time

main := (sys: System) {
    for done in sys.tasks.over(&[60, 0, 60], 3, (minutes) {
        _ = sys.clock.sleep(minutes * time.minute)
        "slept {minutes}"
    }) {
        sys.stdout.print("the first: {done}")
        break
    }
}
```
```output
the first: slept 0
```

To give up after a while, set a timeout where the waiting happens: on the stream, on the client, or `Options(timeout = ..)` for a program.

## Hand work over through a queue
```
use std.tasks

main := (sys: System) {
    jobs: tasks.Queue(str) = sys.tasks.queue(8)
    for count in sys.tasks.over(&[True, False], 2, (makes) -> int {
        mut taken := 0
        if makes {
            for job in ["a", "b", "c"] { jobs.push(job).expect("open") }
            jobs.close()
        } else {
            while jobs.pop().expect("not stopped") is Some(_) { taken += 1 }
        }
        taken
    }) {
        if count > 0 { sys.stdout.print("{count} done") }
    }
}
```
```output
3 done
```

`sys.tasks.shared(value)` is a value that several tasks change, and `sys.tasks.pool` is for work that finds more work, like a tree of directories.
