# std.archive

Read and write [tar](tar.md) and [zip](zip.md) archives, either whole as a `List(u8)` or [member by member](#member-by-member), or [unpack](#into-a-directory) one into a directory.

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
An `archive.Entry` has these fields. All but `name` have a default.

| Field | Holds |
|---|---|
| `name` | the path in the archive |
| `bytes` | the content of a file |
| `kind` | `File`, `Dir`, `Symlink` or `Hardlink` |
| `target` | where a link points |
| `mode` | `Option(int)`, the Unix permission bits |
| `modified` | nanoseconds since 1970 |

`permissions()` is the mode, or the usual one for the kind.

| Function | Gives |
|---|---|
| `tar.read(&bytes)` | `Result(List(archive.Entry), archive.Error)` of ustar, pax and GNU archives |
| `tar.write(&entries)` | `List(u8)`: ustar, with pax records for long names and times before 1970 |
| `zip.read(&bytes, most)` | the same as `tar.read`, for zip with stored and deflated members and zip64 counts |
| `zip.write(&entries)` | `List(u8)`, each file deflated when that makes it smaller |

## What is refused

- A name that is empty or absolute, has a zero byte, or leads out of the directory with `..` is `Unsafe`.
- Devices and sparse files in tar, and encrypted members or unknown compression methods in zip, are `Unsupported`.
- A zip archive that two readers could take differently is `Corrupt`: a list of members that does not match its own count and size, or a name, method, size or sum that differs at the data. So are members that overlap.
- What a pax header says for all members that follow counts for each of them.
- Members with the same name are all given. Which one counts is up to you.
- `zip.read` checks each CRC, and returns `TooLarge` for more than `most` unpacked bytes, 1 GiB by default.

## Zip limits

- Times have steps of 2 seconds and run from 1980 to 2107.
- Zip has no hard links: `zip.write` panics on one, and on a member of 4 GB.
- An archive over 4 GB gets zip64 offsets.

## Member by member

Use these for an archive that may not fit in memory:

| Type | Takes | Does |
|---|---|---|
| `tar.Reader.new(from)` | any `io.Reader` | `next()` gives the next `Option(archive.Entry)` without its bytes, `read(most)` those in pieces, `left()` how many are still to come |
| `tar.Writer.new(to)` | any `io.Writer` | `push(&entry)`, or `begin(&entry, size)` and `write(&piece)` for a member that comes in pieces; `finish()` |
| `zip.Reader.new(from, most)` | an `archive.Source`, which reads and seeks, as an `fs.File` | `next()`, `read(most)` and `left()`, as for tar |
| `zip.Writer.new(to)` | any `io.Writer` | the same as for tar |

- **Call `finish`**, or the archive is cut short.
- A single member can be larger than memory. For one started with `begin`, zip compresses in pieces and writes the sizes after the data, as 64 bits when it is large.
- The read that reaches the end of a zip member checks its CRC.
- Zip keeps its list of members at the end, so reading needs a source that can seek.
- An error of the source or sink is `archive.Stream`.

A compressed tar is [`compress.unpack`](compress.md) followed by `tar.read`, as in the example at the top.

## Into a directory

`archive.unpack(&mut reader, &dir, most = ..)` writes what a `tar.Reader` or `zip.Reader` gives below an [`fs.Dir`](../system/fs.md). **Nothing gets out of that directory**, whoever made the archive:

- A link that is absolute or leads out is `Unsafe`, and so is a member or hard link whose path goes through a link. `..` is only allowed at the front of a link's target.
- It writes at most `most` bytes, 1 GiB by default, and everything counts: the bytes of each file and of each copy for a hard link, those of every name and link target, and 512 for each member and for each directory that is made on the way to one. More is `TooLarge`.
- Modes stay, without write access for others and without setuid, setgid and sticky bits. The owner can always use a directory. Times are not set. A hard link becomes a copy.
- Devices and FIFOs of a tar are `Unsupported`. In a zip they are files.
- On Windows, a name that it cannot open again is `Unsafe`: a device like `NUL`, a dot or a space at the end, as in `a.`, and a `:`. Linux and macOS have such files, and there they are written.

What has the same name is replaced, except a directory that is not empty. After an error the members before it are there, and maybe a part of the next, so unpack into a new directory and rename it at the end.

## Example

```
use std.archive
use std.archive.tar
use std.fs
use std.testing

main := (sys: System) -> Result(()) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    packed := tar.write(&[
        archive.Entry("notes/a.txt", "hello".bytes())
        archive.Entry("out", kind = archive.Symlink, target = "../secrets")
    ])
    mut from := tar.Reader.new(testing.input(str.from(&packed)))
    sys.stdout.print("{archive.unpack(&mut from, temp.dir()) is Err(archive.Unsafe(_))}")
    sys.stdout.print("{fs.read_str(temp.dir(), "notes/a.txt")?}")
    Ok(())
}
```
```output
True
hello
```

```test
use std.archive

test "members and what is wrong" {
    archive.Entry("d", kind = archive.Dir).permissions() == 0x1ED
    archive.TooLarge(3).str() == "more than 3 bytes when unpacked"
}
```
