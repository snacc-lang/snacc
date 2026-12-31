# std.archive

`std.archive.tar` and `std.archive.zip` read an archive that is a `List(u8)` into a list of members, and write one from it; they also go [member by member](#member-by-member). They unpack to no files, so nothing lands where it should not: who unpacks writes each member through an [`fs.Dir`](../system/fs.md).

```parts
use std.archive
use std.archive.tar
use std.compress
use std.lists

// The names in a `.tar.gz`.
names := (src: &List(u8)) -> Result(List(str)) {
    all := tar.read(&compress.unpack(src)?)?
    Ok(all.map((one) { one.name.copy() }))
}
```

## Members
An `archive.Entry` has `name`, `bytes` of a file, `kind` (`File`, `Dir`, `Symlink` or `Link`), `target` of a link, `mode`, an `Option(int)` with the bits of Unix, and `modified` in nanoseconds since 1970. All but the name have a default. `permissions()` is the mode, or what is usual for the kind.

| Function | Gives |
|---|---|
| `tar.read(&bytes)` | `Result(List(archive.Entry), archive.Error)` of ustar, pax and GNU archives |
| `tar.write(&entries)` | `List(u8)`: ustar, with pax records for long names and times before 1970 |
| `zip.read(&bytes, most)` | the same as `tar.read`, for zip with stored and deflated members and zip64 counts |
| `zip.write(&entries)` | `List(u8)`, each file deflated when that makes it smaller |

A name that is absolute, has a zero byte or leads out of the directory with `..` is `Unsafe`, so no member lands elsewhere. Devices and sparse files of tar, and encrypted members of zip, are `Unsupported`. `zip.read` checks each CRC and gives `TooLarge` for more than `most` unpacked bytes, 1 GB unless said otherwise. Zip keeps times in steps of 2 seconds from 1980 to 2107 and has no hard links: `zip.write` panics for one, and for a member of 4 GB. An archive of more than 4 GB gets zip64 offsets.

## Member by member

For an archive that need not fit in memory:

| Type | Takes | Does |
|---|---|---|
| `tar.Reader.new(from)` | any `io.Reader` | `next!()` gives the next `Option(archive.Entry)` without its bytes, `read!(most)` those in pieces, `left()` how many are still to come |
| `tar.Writer.new(to)` | any `io.Writer` | `push!(&entry)`, or `begin!(&entry, size)` and `write!(&piece)` for a member that comes in pieces; `finish!()` |
| `zip.Reader.new(from, most)` | an `archive.Source`, which reads and seeks, as an `fs.File` | `next!()`, `read!(most)` and `left()`, as for tar |
| `zip.Writer.new(to)` | any `io.Writer` | the same as for tar |

A member can be larger than memory. Zip packs one of `begin!` in pieces, puts its sizes behind the data and takes 64 bits for them when it is large; the read that reaches the end of a member checks its sum. Zip has its list of members at the end, so reading it needs a source that can seek. An error of the source or sink is `archive.Stream`. Without `finish!` an archive is cut short.

A compressed tar is `compress.unpack` and then `tar.read`, see [encoding](../README.md).

## Example

```test
use std.archive

test "members and what is wrong" {
    archive.Entry("d", kind = archive.Dir).permissions() == 0x1ED
    archive.TooLarge(3).str() == "more than 3 bytes when unpacked"
}
```
