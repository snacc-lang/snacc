# CPU time of a program

`cpu()` of a `Child` or `Stream` says how much CPU time a program of [std.process](../process.md) used, in nanoseconds, and `Options(cpu = Some(time.minute))` limits it.

The clock also counts what other programs do meanwhile. CPU time is only what this one computes, on all of its cores together and with what the system does for it. So it tells a program that is slow on a busy machine from one that never ends. A program that waits uses none.

| | `cpu()` while it runs | `cpu()` once its code was asked for | `Options.cpu` |
|---|---|---|---|
| Linux | it and every process below it, in steps of 10 ms for each | it, and those below it that were waited for | for each process by itself, in whole seconds rounded up. Ends with `Killed(9)` |
| macOS | the same, but not those of another user | the same | the same, but with `Killed(24)`, and one that catches signal 24 goes on |
| Windows | all that is in its job, or was | the same | for its job as a whole, without what the system does for it. Ends with `Exited(0xC000_0044)` |

- Below it are those it started, those they started, and who stays in its process group when the one that started it has ended. One that left the group and whose parent has ended is not found.
- While something below it ends, a single look can miss its time or count it twice.
- What nobody waits for is lost when it ends: one whose parent has ended before, or whose parent ignores `SIGCHLD` on Linux. So `cpu()` can fall, and stay lower. On Windows it only grows.
- A look reads what the system says of every process, about 10 microseconds for each: a few times a second is fine, in a tight loop is not.
- On Windows a child in the foreground counts alone, without what it starts.
- Windows looks at the limit only every few seconds: with one of a second, programs ran for seven. The code is its `STATUS_QUOTA_EXCEEDED`.
- On Linux and macOS the limit is not for all of them together. One below your child can run into it while the child goes on, and still ends with 0.
- On Linux the limit goes by the ticks of the system, and `cpu()` is exact. On a busy machine a program can so reach its limit before `cpu()` says as much.
- The limit is never above the one that your program has itself, as from `ulimit -t`.

## std.process

A program that asks what others used, and gives one a limit.

```
use std.io
use std.process
use std.strings
use std.time

enough := 100 * time.millisecond
// Where the system says nothing of CPU time, each ends here and not never.
patient := process.Options(timeout = Some(time.minute))

main := (sys: System) -> Result((), io.Error) {
    me := sys.process.current()?
    if sys.args() == ["computes"] {
        mut n := 1
        while n > 0 { n = n % 7 + 1 }
    }
    // Starts one that computes, and only waits itself.
    if sys.args() == ["asks"] { _ = me.run(&["computes"])? }
    // The same, until that one has used enough, and then says so and waits for a line.
    if sys.args() == ["ends"] {
        mut one := me.start(&["computes"], patient.copy())?
        while one.cpu()? < enough and one.poll(10 * time.millisecond)? is None { }
        _ = one.stop(0)?
        sys.stdout.print("done")
        _ = sys.stdin.read(1)?
    }
    if sys.args() != [] { return Ok(()) }
    for what in ["computes", "asks"] {
        mut one := me.start(&[what], patient.copy())?
        while one.cpu()? < enough and one.poll(10 * time.millisecond)? is None { }
        sys.stdout.print("{what}: {one.poll()?}")
        _ = one.stop(0)?
    }
    // What its child took counts after that has ended, and after it has ended itself.
    mut other := me.stream(&["ends"])?
    said := str.from(&other.read(100)?).trim().copy()
    before := other.cpu()?
    code := other.status()?
    sys.stdout.print("{said}: {before >= enough} {code} {other.cpu()? >= enough}")
    // One that gets a second, and wants more.
    mut last := me.start(&["computes"], process.Options(cpu = Some(time.second), timeout = Some(time.minute)))?
    sys.stdout.print("{last.ending()? == process.Exited(0)}")
    Ok(())
}
```
```output
computes: None
asks: None
done: True 0 True
False
```
