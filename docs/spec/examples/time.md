# std.time

```test
use std.testing
use std.time

test "durations" {
    time.print(90 * time.second) == "1m30s"
    time.brief(26_312 * time.millisecond) == "26.3s"
    time.parse("1m30s") == Some(90 * time.second)
    time.parse("soon") == None
}
test "clocks" {
    // `&sys.clock` in a program. This one goes on only when it sleeps.
    clock := testing.clock(0)
    var watch := time.Stopwatch.new(&clock)
    limit := time.Deadline.new(&clock, 3 * time.second)
    clock.sleep(2 * time.second)?
    watch.elapsed() == 2 * time.second
    watch.lap!() == 2 * time.second
    watch.elapsed() == 0
    limit.left() == time.second
    clock.sleep(time.second)?
    limit.has_passed()
    clock.now() == 3 * time.second
    clock.steady() == clock.now()
}
```
