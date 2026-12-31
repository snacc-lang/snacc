# std.hash

`hash.of(&x)` gives one `int` for any value that `==` can compare, the same for two that are equal: [equality](../../language/values.md#equality). It is for tables in memory, and another release may give another number. What is kept or sent takes one of the sums below.

Sums that find accidents, not forgeries: for those there is [std.crypto](../crypto/hashes.md). Each is a module of its own, and `of(&bytes)` gives the sum of a `List(u8)`.

| Module | Is | Gives | Also |
|---|---|---|---|
| `std.hash.crc32` | CRC-32 of gzip, zip and png | `u32` | `before`: that of the bytes in front. `of_slice(&bytes, from, to)` is that of a part |
| `std.hash.crc32c` | CRC-32C of Castagnoli, as iSCSI and ext4 have it | `u32` | the same as `crc32` |
| `std.hash.crc64` | CRC-64 of xz | `u64` | the same as `crc32` |
| `std.hash.adler32` | Adler-32 of zlib | `u32` | `before`, 1 at the start |
| `std.hash.xxh64` | XXH64, the checksum of Zstandard | `u64` | `seed`, and a `Hasher` |
| `std.hash.xxh3` | XXH3, the fastest and best mixed of them | `u64` from `of`, and `Wide(high, low)` from `of128` | `seed` |

What comes in pieces goes to `xxh64.Hasher.new(seed = 0)`: `push!(&bytes)`, or `push_slice!(&bytes, from, to)` for a part of a list, and `finish()`, which gives the sum of all that came so far.

## Example

```test
use std.hash

Point := (x: int, y: int)
test "one number for equal values" {
    hash.of(&Point(1, 2)) == hash.of(&Point(1, 2))
    hash.of(&"a") != hash.of(&"b")
}
```

## std.hash.crc32

```test
use std.hash.crc32

test "in one piece and in two" {
    crc32.of(&"123456789".bytes()) == 0xCBF43926
    first := crc32.of(&"12345".bytes())
    crc32.of(&"6789".bytes(), before = first) == 0xCBF43926
    crc32.of_slice(&"<123456789>".bytes(), 1, 10) == 0xCBF43926
}
```

## std.hash.crc32c

```test
use std.hash.crc32c

test "in one piece and in two" {
    crc32c.of(&"123456789".bytes()) == 0xE3069283
    first := crc32c.of(&"12345".bytes())
    crc32c.of(&"6789".bytes(), before = first) == 0xE3069283
    crc32c.of_slice(&"<123456789>".bytes(), 1, 10) == 0xE3069283
}
```

## std.hash.crc64

```test
use std.hash.crc64

test "in one piece and in two" {
    crc64.of(&"123456789".bytes()) == 0x995DC9BBDF1939FA
    first := crc64.of(&"12345".bytes())
    crc64.of(&"6789".bytes(), before = first) == 0x995DC9BBDF1939FA
    crc64.of_slice(&"<123456789>".bytes(), 1, 10) == 0x995DC9BBDF1939FA
}
```

## std.hash.adler32

```test
use std.hash.adler32

test "in one piece and in two" {
    adler32.of(&"Wikipedia".bytes()) == 0x11E60398
    first := adler32.of(&"Wiki".bytes())
    adler32.of(&"pedia".bytes(), before = first) == 0x11E60398
    // A part of a list, without a copy of it.
    adler32.of_slice(&"Wikipedia".bytes(), 0, 4) == first
}
```

## std.hash.xxh3

```test
use std.hash.xxh3

test "64 and 128 bits" {
    bytes := "".bytes()
    xxh3.of(&bytes) == 0x2D06800538D394C2
    wide := xxh3.of128(&bytes, seed = 0)
    wide.low == 0x6001C324468D497F
    wide.high != wide.low
}
```

## std.hash.xxh64

```test
use std.hash.xxh64

test "at once and in pieces" {
    xxh64.of(&"abc".bytes()) == 0x44BC2CF5AD770999
    mut hasher := xxh64.Hasher.new()
    hasher.push!(&"a".bytes())
    hasher.push_slice!(&"xbcx".bytes(), 1, 3)
    hasher.finish() == xxh64.of(&"abc".bytes())
}
test "another seed, another sum" {
    xxh64.of(&"abc".bytes(), seed = 1) != xxh64.of(&"abc".bytes())
}
```
