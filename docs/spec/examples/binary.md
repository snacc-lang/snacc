# std.encoding.binary

```test
use std.encoding.binary

test "a length in front of what follows" {
    mut out: List(u8) = []
    binary.push(&mut out, u32(258), binary.Big)
    out == [0, 0, 1, 2]
    length: u32 = binary.read(&out, 0, binary.Big)
    length == 258
    binary.put(&mut out, 0, u32(1))
    out == [1, 0, 0, 0]
}
```
