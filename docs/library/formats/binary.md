# std.encoding.binary

Reads and writes integers in a list of bytes, for file formats and protocols. It works with any [integer type](../../language/values.md#integers), and the type sets the width.

| Function | Does |
|---|---|
| `read(&bytes, at)` | returns the integer that starts at `at`. Panics if not all of its bytes are there |
| `get(&bytes, at)` | the same, as an `Option` that is `None` instead |
| `put(&mut bytes, at, value)` | overwrites the bytes at `at` |
| `push(&mut bytes, value)` | appends at the end |

The byte order is little-endian. Pass `binary.Big` as the last argument for big-endian, which most network protocols use.

## Example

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
test "what may be cut off" {
    short: List(u8) = [1, 2, 3]
    length: Option(u32) = binary.get(&short, 0)
    length == None
}
```
