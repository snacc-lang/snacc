# std.date.zones

Converts between moments and local time in zones of the IANA database. A [`Date`](time.md#stddate) is UTC everywhere else. Only what you pass to `resolve` and get from `date()` is local time in the zone.

```parts
use std.date
use std.date.zones

meeting := (sys: System) -> Result {
    db := zones.open(&sys.fs, &sys.env)?
    zurich := zones.read(&db, "Europe/Zurich")?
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

## Getting a zone

| Function | Gives |
|---|---|
| `zones.open(&sys.fs, &sys.env)` | the zone directory: `TZDIR`, or `/usr/share/zoneinfo`. `io.Unsupported` on Windows without `TZDIR` |
| `zones.read(&dir, name)` | `Result(Zone, io.Error)` from any `fs.Reader` with TZif files. `io.Corrupt` for a file that isn't one |
| `zones.tzif(name, &bytes)` | `Option(Zone)` from the bytes of a TZif file |
| `zones.system(&sys.fs, &sys.env)` | the system's zone: from `TZ` (a name, a path or a rule), else `/etc/localtime`. It never falls back to UTC |
| `zones.system_name(&sys.fs, &sys.env)` | `Result(str, io.Error)`, only its name |
| `zones.utc()` | the zone `UTC` |
| `zones.fixed(ahead)` | `Option(Zone)`, always that many nanoseconds ahead of UTC, or behind it below 0. `None` from 24 hours on, and for a part of a second |

## Using a zone

| Call | Gives |
|---|---|
| `zone.name()`, `zone.at(moment)` | the name; the `Time` at that many nanoseconds since 1970 |
| `zone.resolve(&day)` | `Option` of a `Local`: `One(Time)`, `Gap(Time, Time)` or `Overlap(Time, Time)`. `None` more than 292 years from 1970 |
| `local.single()`, `.earlier()`, `.later()` | `single` is an `Option(Time)`, set when there is exactly one; the others give the earlier and later candidate |
| `at.date()`, `.offset()`, `.abbr()`, `.is_dst()`, `.unix()` | the local date and time, nanoseconds ahead of UTC, an abbreviation like `CET`, daylight saving as the database has it, and the moment |
| `"{at}"` | `2026-03-29T03:30:00+02:00`, or `Z` at offset zero. Old local mean time has seconds in its offset, as in `-00:25:21` |
| `zones.parse(text)` | `Result(Time, date.Error)` that keeps the offset of the text, with no abbreviation. `date.Date.parse` converts to UTC instead. Neither reads a trailing `[Europe/Zurich]` |

- In a gap, where the clocks jump forward, `earlier` and `later` are the requested time shifted back and forward by the size of the jump.
- Two `Time`s compare by the moment alone.
- For the same time tomorrow, resolve the next day, `at.date().plus(days = 1)`, instead of adding 24 hours.

## Where the data comes from

No zone rules are built in, since they change several times a year. Your program is as correct as the files it reads. Files that count leap seconds, such as those under `right/`, are `io.Corrupt`.

**Windows has no zone files**, so your program has to bring them: the package [tzdata](https://github.com/snacc-lang/packages/tree/main/tzdata) has all zones in it. A directory for `read` or `TZDIR` works too, or the bytes for `tzif`. `system` works with `TZDIR` or a rule in `TZ`. `system_name` asks the ICU of Windows for the IANA name, from Windows 10 1903 on, and is `io.Unsupported` on older versions and where there is no ICU, as in Wine.

## Example

```test
use std.date
use std.date.zones
use std.encoding.binary
use std.lists
use std.testing
use std.time

// The smallest TZif file: one kind of time, and the rule behind it.
file := (rule: str) -> List(u8) {
    mut out: List(u8) = []
    for _ in 0..2 {
        out.extend(&"TZif2".bytes())
        out.extend(&List.repeat(u8(0), 15))
        for count in [0, 0, 0, 0, 1, 4] { binary.push(&mut out, u32(count), binary.Big) }
        out.extend(&List.repeat(u8(0), 6))
        out.extend(&"GMT\x00".bytes())
    }
    out.extend(&"\n{rule}\n".bytes())
    out
}
// In a program the directory is `zones.open(&sys.fs, &sys.env)?`.
test "a moment in a zone, and back" {
    bytes := file("CET-1CEST,M3.5.0,M10.5.0/3")
    disk := testing.dir([("zones/Europe/Zurich", str.from(&bytes))])
    db := zones.open(&disk, &testing.env([("TZDIR", "zones")]))?
    zurich := zones.read(&db, "Europe/Zurich")?
    zurich.name() == "Europe/Zurich"

    noon := zurich.at(date.Date(2026, 7, 1, 10).unix().or(0))
    noon.str() == "2026-07-01T12:00:00+02:00"
    noon.date() == date.Date(2026, 7, 1, 12)
    noon.offset() == 2 * time.hour
    noon.abbr() == "CEST" and noon.is_dst()
    zurich.resolve(&date.Date(2026, 7, 1, 12))?.single() == Some(noon)

    // Clocks go from 2:00 to 3:00: nobody sees 2:30.
    gap := zurich.resolve(&date.Date(2026, 3, 29, 2, 30))?
    gap.single() == None
    gap is zones.Gap(_, _)
    gap.earlier().str() == "2026-03-29T01:30:00+01:00"
    gap.later().str() == "2026-03-29T03:30:00+02:00"

    // And back from 3:00 to 2:00: 2:30 comes twice.
    twice := zurich.resolve(&date.Date(2026, 10, 25, 2, 30))?
    twice is zones.Overlap(first, then) and first < then and then.unix() - first.unix() == time.hour
}
test "bytes that the program brings" {
    Some(zone) := zones.tzif("here", &file("<+0545>-5:45")) else => panic("no zone")
    zone.at(0).str() == "1970-01-01T05:45:00+05:45"
    zones.tzif("here", &"TZif".bytes()) is None
}
test "a text with a distance" {
    Ok(at) := zones.parse("2026-03-29T03:30:00+02:00") else => panic("no time")
    at.offset() == 2 * time.hour and at.date() == date.Date(2026, 3, 29, 3, 30)
    zones.utc().at(at.unix()).str() == "2026-03-29T01:30:00Z"
}
test "a distance without a text" {
    nepal := zones.fixed(5 * time.hour + 45 * time.minute)?
    nepal.at(0).str() == "1970-01-01T05:45:00+05:45" and nepal.name() == "+05:45"
    nepal.resolve(&date.Date(1970, 1, 1, 5, 45))?.single()?.unix() == 0
    zones.fixed(24 * time.hour) is None
}
```

`zones.system` reads `TZ`, which can also be a rule:

```
use std.date.zones
use std.testing

main := (sys: System) -> Result {
    env := testing.env([("TZ", "JST-9")])
    zone := zones.system(&sys.fs, &env)?
    sys.stdout.print("{zone.at(0)} {zones.system_name(&sys.fs, &env)?}")
    Ok(())
}
```
```output
1970-01-01T09:00:00+09:00 JST-9
```
