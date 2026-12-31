# std.encoding.binary

Integers in bytes, of any type of [integers](../../language/values.md#integers): the width is that of the type.

| Function | Does |
|---|---|
| `read(&bytes, at)` | gives the integer that begins there |
| `get(&bytes, at)` | the same as an `Option`, `None` where not all of it is there |
| `put(&mut bytes, at, value)` | puts one where others stood |
| `push(&mut bytes, value)` | adds one at the end |

The low byte comes first. With `binary.Big` as the last argument the high byte does, as in most protocols. A place where not all of its bytes are there panics.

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
