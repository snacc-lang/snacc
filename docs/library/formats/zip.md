# std.archive.zip

Reads and writes zip archives with stored and deflated members, including zip64. `zip.write` deflates a file when that makes it smaller. Members, errors and limits are in [std.archive](archive.md).

`zip.read` and `zip.write` work on a whole archive in memory:

```test
use std.archive
use std.archive.zip

test "there and back" {
    packed := zip.write(&[archive.Entry("a", "text".bytes())])
    Ok(back) := zip.read(&packed) else => panic("unreadable")
    back[0].name == "a" and back[0].bytes == "text".bytes()
    zip.read(&packed, most = 3) == Err(archive.TooLarge(3))
}
```

`zip.Writer` and `zip.Reader` go one member at a time, for an archive that may not fit in memory. A `Reader` needs a source that can seek, such as an `fs.File`.

`most` is the same for both ways of reading: the unpacked bytes of all members together, 1 GiB unless you say. `zip.Reader.new(file, most = int.max())` reads any size.

```test
use std.archive
use std.archive.zip
use std.strings
use std.testing

test "member by member" {
    out := testing.output()
    mut writer := zip.Writer.new(out)
    writer.push!(&archive.Entry("a", "one".bytes()))?
    writer.push!(&archive.Entry("b", "two".repeat(100).bytes()))?
    writer.finish!()?
    mut reader := zip.Reader.new(testing.input(writer.sink().str()))?
    reader.next!()? is Some(a) and a.name == "a"
    reader.read!(100)? == "one".bytes()
    reader.next!()? is Some(b) and b.name == "b"
    reader.left() == 300
    reader.read!(3)? == "two".bytes()
    reader.next!()? == None
}
```

A large member can be written and read in pieces:

```test
use std.archive
use std.archive.zip
use std.strings
use std.testing

test "a member in pieces" {
    mut writer := zip.Writer.new(testing.output())
    writer.begin!(&archive.Entry("big"), 4_000_000)?
    for _ in 0..1000 { writer.write!(&"abcd".repeat(1000).bytes())? }
    writer.begin!(&archive.Entry("small"), 3)?
    writer.write!(&"end".bytes())?
    writer.finish!()?
    packed := writer.sink().str()
    packed.len() < 100_000
    mut reader := zip.Reader.new(testing.input(packed.copy()))?
    reader.next!()? is Some(big) and big.name == "big"
    mut count := 0
    while {
        got := reader.read!(5000)?
        if got.len() == 0 { break }
        count += got.len()
    }
    count == 4_000_000
    reader.next!()? is Some(small) and small.name == "small"
    reader.read!(10)? == "end".bytes()
    // What `zip.read` makes of it is the same.
    Ok(all) := zip.read(&packed.bytes()) else => panic("unreadable")
    all.len() == 2 and all[1].bytes == "end".bytes()
}
```
