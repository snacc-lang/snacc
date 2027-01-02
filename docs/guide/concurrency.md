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

To give up after a while, set a timeout where the waiting happens: on the stream, on the client, or `Options(timeout = ..)` for a program. For several steps together, `sys.tasks.within(2 * time.second, () { .. })` gives one time for all that the function does.

## Hand work over through a queue
```
use std.io
use std.tasks

main := (sys: System) -> Result(()) {
    jobs: tasks.Queue(str) = sys.tasks.queue(2)
    make := () -> Result((), io.Error) {
        for job in ["a", "b", "c"] { jobs.push(job)? }
        jobs.close()
        Ok(())
    }
    take := () -> Result((), io.Error) {
        mut taken := 0
        while jobs.pop()? is Some(_) { taken += 1 }
        sys.stdout.print("{taken} done")
        Ok(())
    }
    for done in sys.tasks.together(&[make, take], (work) { work() })? { done? }
    Ok(())
}
```
```output
3 done
```

`together` has one task for each item, here a function each, and begins once all of them are there. Use it whenever tasks wait for each other. `over` can have fewer tasks than you ask for, or none beside your own, and then the one that fills the queue would wait for ever.

`sys.tasks.shared(value)` is a value that several tasks change, and `sys.tasks.pool` is for work that finds more work, like a tree of directories.
