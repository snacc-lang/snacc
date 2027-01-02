# Time

Clocks, durations and calendar dates. A program reads the time through a `&time.Clock`, which is [`sys.clock`](../../language/system.md). For time zones, see [std.date.zones](zones.md).

## std.time

A moment or a duration is an `int` of nanoseconds. Write durations with the constants `microsecond`, `millisecond`, `second`, `minute`, `hour` and `day`, as in `2 * time.second`.

- `time.print` and `time.parse` write a duration for people and read it back.
- A `Clock` has a wall clock, `now`, and one that never goes back, `steady`. Measure with `steady`, as `time.Stopwatch` and `time.Deadline` do.

`snacc doc time` lists all of it, with what each does.

## std.date

A `Date` is in UTC. You can leave out the fields after the day: `date.Date(2026, 12, 29)`. An earlier date compares as less.

A field out of range carries over, so `Date(2026, 1, 32) == Date(2026, 2, 1)` and prints as the latter. The fields themselves keep the values you gave.

`plus` adds years and months first, then days. A day that the new month lacks becomes its last day: one month after 31 January is 28 February (29 in a leap year), and two months after it is 31 March. So adding a month and taking it away may not get you back.

`snacc doc date` lists the rest.

## std.date.layouts
Other forms than RFC 3339 go by a pattern, in which `%` and the name of a part stand for that part and `%%` for a `%`.

| Name | Is |
|---|---|
| `%year` | four digits |
| `%month`, `%day`, `%hour`, `%minute`, `%second` | two digits |
| `%hour12`, `%ampm` | `01` to `12`, and `AM` or `PM`, always together |
| `%-day`, `%-month`, `%-hour12` and so on | the numbers of two digits without a zero in front. One with zeros is read too |
| `%millisecond`, `%microsecond`, `%nanosecond` | three, six and nine digits, of the same second |
| `%monthname`, `%month3` | `September`, `Sep` |
| `%weekday`, `%weekday3` | `Tuesday`, `Tue` |
| `%offset` | printed as `+00:00`; `Z`, `+01:00` or `+0100` is read and taken off |

`layouts.Layout.new(pattern)` reads a pattern, and the layout has `print` and `parse`.

The names are English, and what is printed for the years 0 to 9999 reads back the same. So behind a number without zeros there has to be a sign that is no digit.

```test
use std.date
use std.date.layouts

test "a pattern" {
    Ok(form) := layouts.Layout.new("%weekday3, %day %month3 %year %hour:%minute") else => panic("pattern")
    day := date.Date(2026, 12, 31, 23, 5)
    form.print(&day) == "Thu, 31 Dec 2026 23:05"
    form.parse("Thu, 31 Dec 2026 23:05") == Ok(day)
    form.parse("Fri, 31 Dec 2026 23:05") is Err(_)
    form.parse("Thu, 31 Dec 2026 23:x5") is Err(why) and why.at == 20
}
test "twelve hours" {
    Ok(form) := layouts.Layout.new("%month3 %-day, %year %-hour12:%minute %ampm") else => panic("pattern")
    form.print(&date.Date(2027, 1, 5, 15, 7)) == "Jan 5, 2027 3:07 PM"
}
```

## std.time in use

```test
use std.testing
use std.time

test "durations" {
    time.print(90 * time.second) == "1m30s"
    time.brief(26_312 * time.millisecond) == "26.3s"
    time.parse("1m30s") == Ok(90 * time.second)
    time.parse("soon") is Err(_)
}
test "clocks" {
    // `&sys.clock` in a program. This one goes on only when it sleeps.
    clock := testing.clock(0)
    mut watch := time.Stopwatch.new(&clock)
    limit := time.Deadline.new(&clock, 3 * time.second)
    clock.sleep(2 * time.second)?
    watch.elapsed() == 2 * time.second
    watch.lap() == 2 * time.second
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
    date.parse("2024-02-29T12:30:00Z") == Ok(day)
    date.parse("2023-02-29") is Err(_)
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
