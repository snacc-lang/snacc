# std.encoding.binary

Reads and writes integers in a list of bytes, for file formats and protocols. It works with any [integer type](../../language/values.md#integers), and the type sets the width.

| Function | Does |
|---|---|
| `read(&bytes, at)` | returns the integer that starts at `at`. Panics if not all of its bytes are there |
| `get(&bytes, at)` | the same, as an `Option` that is `None` instead |
| `take(&bytes, &mut at)` | the same as `get`, and `at` goes on behind the integer |
| `put(&mut bytes, at, value)` | overwrites the bytes at `at` |
| `push(&mut bytes, value)` | appends at the end |
| `read_uint(&bytes, at, size)` | the unsigned integer in `size` bytes, 0 to 8, as a `u64` |
| `get_uint(&bytes, at, size)` | the same, as an `Option` |
| `push_uint(&mut bytes, value, size)` | appends `value` in `size` bytes. Panics if it does not fit |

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

Fields that follow each other are read with `take`, which moves the place on:

```test
use std.encoding.binary

// A name behind its length.
name := (bytes: &List(u8), at: &mut int) -> Option(str) {
    size: u16 = binary.take(bytes, at)?
    to := at + int(size)
    to > bytes.len() => None
    out := str.from_slice(bytes, at, to)
    at = to
    Some(out)
}

test "two names" {
    bytes: List(u8) = [1, 0, 'a', 2, 0, 'b', 'c']
    mut at := 0
    name(&bytes, &mut at) == Some("a")
    name(&bytes, &mut at) == Some("bc")
    name(&bytes, &mut at) == None
}
```

A width that no type has, such as 3 bytes, or that is only known while the program runs:

```test
use std.encoding.binary

test "a length of 3 bytes" {
    mut out: List(u8) = []
    binary.push_uint(&mut out, 258, 3, binary.Big)
    out == [0, 1, 2]
    binary.read_uint(&out, 0, 3, binary.Big) == 258
    binary.get_uint(&out, 1, 3) == None
}
```
