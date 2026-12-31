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
