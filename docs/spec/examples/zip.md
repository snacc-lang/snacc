# std.archive.zip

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

A member at a time, when the archive need not fit in memory. A `zip.Reader` takes an `fs.File`, or whatever else can seek.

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
    reader.next!()? is Some(a) and a.bytes == "one".bytes()
    reader.next!()? is Some(b) and b.bytes.len() == 300
    reader.next!()? == None
}
```
