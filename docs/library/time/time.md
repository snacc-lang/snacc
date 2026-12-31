# Time

Who may ask for the time has a `&time.Clock`, see [system](../../language/system.md). What comes out is a number.

## std.time
`Clock` has `now()` since the start of 1970, `steady()`, which never goes back, and `sleep(nanoseconds)`, a `Result((), io.Error)` that is only an error when a [task](../concurrency/tasks.md) is stopped. Time is an `int` of nanoseconds: `2 * time.second`, and `microsecond`, `millisecond`, `minute`, `hour`, `day`.

| Function | Gives |
|---|---|
| `time.print(nanoseconds)` | `str` for people: `1h30m`, `2.5s`, `40ms` |
| `time.brief(nanoseconds)` | the same with nothing below a tenth of a second, or below a millisecond when it is shorter |
| `time.parse(text)` | `Option(int)`, what `print` gives or any row of numbers with a unit each. A part of a nanosecond is `None` |
| `time.Stopwatch.new(&clock)` | one with `elapsed()`, and `lap!()`, which gives the same and starts again |
| `time.Deadline.new(&clock, after)` | one with `left()`, which is 0 at the end, and `has_passed()`. `int.max()` never comes |

## std.date
A `Date` has `year`, `month`, `day`, `hour`, `minute`, `second` and `nanosecond`, in UTC, and the ones behind the day can be left out: `date.Date(2026, 12, 29)`. The earlier one is less. An out-of-range field carries into the field before it, so a date names one moment: `Date(2026, 1, 32) == Date(2026, 2, 1)`, and it is written as the second. The fields keep what they were given.

| Function | Gives |
|---|---|
| `date.from_unix(moment)` | the `Date` of what a clock gives: `date.from_unix(sys.clock.now())` |
| `day.unix()` | `Option(int)`, the nanoseconds since the start of 1970, `None` more than 292 years from there. What is out of range goes on in what follows, so `Date(2026, 1, 32)` is the first of February |
| `"{day}"` | as RFC 3339 has it: `2026-12-29T14:06:00Z` |
| `date.parse(text)` | `Option(Date)`, of that or of a day alone. A distance like `+01:00`, or one with seconds, is taken off |
| `day.weekday()` | `date.Monday` to `date.Sunday` |
| `day.plus(years, months, days)` | a later `Date`, or an earlier one for numbers below 0. Years and months go first, and a day that the new month does not have becomes its last: one month after 31 January is 28 February, or 29 in a leap year, and two months after it is 31 March. So a month more and a month less need not come back. `days` are counted from there |
| `day.days_until(&other)` | `int`, the days of the calendar between them, whatever the time of day |
| `date.is_leap(year)`, `date.days_in(year, month)` | `bool`, `int` |

## std.time in use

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
    mut watch := time.Stopwatch.new(&clock)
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

## std.date in use

```test
use std.date
use std.time

test "a date" {
    day := date.Date(2024, 2, 29, 12, 30)
    day.str() == "2024-02-29T12:30:00Z"
    day.weekday() == date.Thursday
    date.parse("2024-02-29T12:30:00Z") == Some(day)
    date.parse("2023-02-29") == None
}
test "a date as a moment" {
    date.Date(1970, 1, 2).unix() == Some(24 * time.hour)
    date.from_unix(24 * time.hour) == date.Date(1970, 1, 2)
    // What is out of range carries over.
    date.Date(2023, 12, 32).unix() == date.Date(2024, 1, 1).unix()
}
test "calendar" {
    date.is_leap(2024)
    date.days_in(2023, 2) == 28
    date.Date(2024, 1, 1) < date.Date(2024, 1, 2)
    date.Date(2026, 1, 31).plus(months = 1) == date.Date(2026, 2, 28)
    date.Date(2026, 1, 1).days_until(&date.Date(2026, 3, 1)) == 59
}
```
