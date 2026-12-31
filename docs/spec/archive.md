# Archives

`std.archive.tar` and `std.archive.zip` read an archive that is a `List(u8)` into a list of members, and write one from it. They touch no files, so nothing lands where it should not: who unpacks writes each member through an [`fs.Dir`](system.md#stdfs).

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

A name that is absolute, has a zero byte or leads out of the directory with `..` is `Unsafe`, so no member lands elsewhere. Devices and sparse files of tar, and encrypted members of zip, are `Unsupported`. `zip.read` checks each CRC and gives `TooLarge` for more than `most` unpacked bytes, 1 GB unless said otherwise. Zip keeps times in steps of 2 seconds from 1980 to 2107 and has no hard links: `zip.write` panics for one, and for a member of 4 GB.

A compressed tar is `compress.unpack` and then `tar.read`, see [encoding](encoding.md).
