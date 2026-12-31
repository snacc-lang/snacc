# std.archive.tar

Reads ustar, pax and GNU tar archives and writes ustar, with pax records for long names and times before 1970. Members, errors and limits are in [std.archive](archive.md). For a `.tar.gz`, unpack with [std.compress](compress.md) first.

`tar.read` and `tar.write` work on a whole archive in memory:

```test
use std.archive
use std.archive.tar

test "there and back" {
    all := [
        archive.Entry("d", kind = archive.Dir)
        archive.Entry("d/a", "text".bytes())
    ]
    Ok(back) := tar.read(&tar.write(&all)) else => panic("unreadable")
    back.len() == 2 and back[1].bytes == "text".bytes() and back[1].permissions() == 0x1A4
    tar.read(&tar.write(&[archive.Entry("../up")])) == Err(archive.Unsafe("../up"))
}
```

`tar.Reader` and `tar.Writer` go one member at a time, for an archive that may not fit in memory. They work on any reader or writer, such as an `fs.File` or a connection.

```test
use std.archive
use std.archive.tar
use std.testing

test "member by member" {
    out := testing.output()
    mut writer := tar.Writer.new(out)
    writer.push!(&archive.Entry("a", "one".bytes()))?
    // The bytes of this one come in pieces.
    writer.begin!(&archive.Entry("b"), 6)?
    writer.write!(&"two ".bytes())?
    writer.write!(&"ok".bytes())?
    writer.finish!()?
    mut reader := tar.Reader.new(testing.input(writer.sink().str(), chunk = 100))
    reader.next!()? is Some(a) and a.name == "a"
    // What is not read is left out.
    reader.next!()? is Some(b) and b.name == "b"
    reader.left() == 6
    reader.read!(4)? == "two ".bytes()
    reader.read!(100)? == "ok".bytes()
    reader.read!(100)? == []
    reader.next!()? == None
}
```
