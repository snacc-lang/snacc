# std.date.zones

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
        out.extend!(&"TZif2".bytes())
        out.extend!(&List.repeat(u8(0), 15))
        for count in [0, 0, 0, 0, 1, 4] { binary.push(&mut out, u32(count), binary.Big) }
        out.extend!(&List.repeat(u8(0), 6))
        out.extend!(&"GMT\x00".bytes())
    }
    out.extend!(&"\n{rule}\n".bytes())
    out
}
// In a program the directory is `zones.open(&sys.fs, &sys.env)?`.
test "a moment in a zone, and back" {
    bytes := file("CET-1CEST,M3.5.0,M10.5.0/3")
    disk := testing.dir([("zones/Europe/Zurich", str.from(&bytes))])
    db := zones.open(&disk, &testing.env([("TZDIR", "zones")]))?
    zurich := zones.load(&db, "Europe/Zurich")?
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
    Some(at) := zones.parse("2026-03-29T03:30:00+02:00") else => panic("no time")
    at.offset() == 2 * time.hour and at.date() == date.Date(2026, 3, 29, 3, 30)
    zones.utc().at(at.unix()).str() == "2026-03-29T01:30:00Z"
}
```

`TZ` says which zone the system is set to, and can be a rule of its own. Without it, `/etc/localtime` does:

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
