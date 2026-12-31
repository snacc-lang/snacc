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

## std.date.zones
What clocks show in a zone of the IANA database. A `Date` is UTC everywhere else; to `resolve` and from `date()` it holds the fields that the clocks of the zone show.

```parts
use std.date
use std.date.zones

meeting := (sys: System) -> Result {
    db := zones.open(&sys.fs, &sys.env)?
    zurich := zones.load(&db, "Europe/Zurich")?
    sys.stdout.print("{zurich.at(sys.clock.now())}")
    zurich.resolve(&date.Date(2027, 3, 28, 2, 30)) is {
        Some(zones.One(at)) => sys.stdout.print("{at}")
        Some(zones.Gap(before, after)) => sys.stdout.print("skipped: {before} or {after}")
        Some(zones.Overlap(first, second)) => sys.stdout.print("twice: {first} and {second}")
        None => sys.stdout.print("too far away")
    }
    Ok(())
}
```

| Function | Gives |
|---|---|
| `zones.open(&sys.fs, &sys.env)` | the directory of zones: what `TZDIR` names, or `/usr/share/zoneinfo`. `io.Unsupported` on Windows without `TZDIR` |
| `zones.load(&dir, name)` | `Result(Zone, io.Error)` from any `fs.Reader` with TZif files. `io.Corrupt` for a file that is none |
| `zones.tzif(name, &bytes)` | `Option(Zone)` of the bytes of one |
| `zones.system(&sys.fs, &sys.env)` | the zone of the system: of `TZ`, which can be a name, a path or a rule, else of `/etc/localtime`. Nothing falls back to UTC |
| `zones.system_name(&sys.fs, &sys.env)` | `Result(str, io.Error)`, its name alone |
| `zones.utc()` | the zone `UTC` |
| `zone.name()`, `zone.at(moment)` | the name, and the `Time` at nanoseconds since 1970 |
| `zone.resolve(&day)` | `Option` of a `Local`: `One(Time)`, `Gap(Time, Time)` or `Overlap(Time, Time)`. `None` more than 292 years from 1970 |
| `local.single()`, `.earlier()`, `.later()` | the `Option(Time)` when there is one, the first and the last that can be meant. In a gap these are what the clocks show before and after they jump by as much |
| `at.date()`, `.offset()`, `.abbr()`, `.is_dst()`, `.unix()` | the fields on the clock, nanoseconds ahead of UTC, `CET`, daylight saving as the database has it, and the moment |
| `"{at}"` | `2026-03-29T03:30:00+02:00`, `Z` where nothing is ahead. Old local mean time has seconds, as in `-00:25:21` |
| `zones.parse(text)` | `Option(Time)` that keeps the distance of the text, with no abbreviation. `date.parse` gives UTC instead. Neither reads `[Europe/Zurich]` behind it |

Two `Time`s are equal, and one is before the other, by the moment alone. For the same time tomorrow, resolve the next day, not 24 hours later: `at.date().plus(days = 1)`.

The rules change several times a year, so none are built in, and a program is as right as the files that it reads.

**Windows** has no such files. `system_name` asks its ICU for the IANA name, from Windows 10 1903 on, and is `io.Unsupported` before that and where there is none, as in Wine. The data is for the program to bring: a directory for `load`, or the one that `TZDIR` names, or the bytes for `tzif`. `system` works with `TZDIR` or a rule in `TZ`.

Files that count leap seconds, as those below `right/`, are `io.Corrupt`.

