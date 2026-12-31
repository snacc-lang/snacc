# std.archive.tar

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
