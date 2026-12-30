# Time

Who may ask for the time has a `&time.Clock`, see [system](system.md). What comes out is a number.

## std.time
`Clock` has `now()` since the start of 1970, `steady()`, which never goes back, and `sleep(nanoseconds)`, a `Result((), io.Error)` that is only an error when a [task](concurrency.md) is stopped. Time is an `int` of nanoseconds: `2 * time.second`, and `microsecond`, `millisecond`, `minute`, `hour`, `day`.

| Function | Gives |
|---|---|
| `time.print(nanoseconds)` | `str` for people: `1h30m`, `2.5s`, `40ms` |
| `time.brief(nanoseconds)` | the same with nothing below a tenth of a second, or below a millisecond when it is shorter |
| `time.parse(text)` | `Option(int)`, what `print` gives or any row of numbers with a unit each. A part of a nanosecond is `None` |
| `time.Stopwatch.new(&clock)` | one with `elapsed()`, and `lap!()`, which gives the same and starts again |
| `time.Deadline.new(&clock, after)` | one with `left()`, which is 0 at the end, and `has_passed()`. `int.max()` never comes |

## std.date
A `Date` has `year`, `month`, `day`, `hour`, `minute`, `second` and `nanosecond`, in UTC, and the ones behind the day can be left out: `date.Date(2026, 12, 29)`. The earlier one is less. A field that is out of range goes on into the one before it, and a date is the moment that this names: `Date(2026, 1, 32) == Date(2026, 2, 1)`, and it is written as the second. The fields keep what they were given.

| Function | Gives |
|---|---|
| `date.from_unix(moment)` | the `Date` of what a clock gives: `date.from_unix(sys.clock.now())` |
| `day.unix()` | `Option(int)`, the nanoseconds since the start of 1970, `None` more than 292 years from there. What is out of range goes on in what follows, so `Date(2026, 1, 32)` is the first of February |
| `"{day}"` | as RFC 3339 has it: `2026-12-29T14:06:00Z` |
| `date.parse(text)` | `Option(Date)`, of that or of a day alone. A distance like `+01:00` is taken off |
| `day.weekday()` | `date.Monday` to `date.Sunday` |
| `date.is_leap(year)`, `date.days_in(year, month)` | `bool`, `int` |
