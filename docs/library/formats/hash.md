# std.hash

Hashes for tables in memory, and checksums for data that you store or send.

`hash.of(&x)` returns an `int` for any `Eq` value (all that `==` compares, but floats and what holds one), the same for [equal values](../../language/values.md#equality). Use it only in memory: another release may return another number.

## Checksums

Checksums catch accidental damage, not tampering. For that use [std.crypto](../crypto/hashes.md). Each one is a module of its own, and `of(&bytes)` gives the checksum of a `List(u8)`.

| Module | Is | Gives | Also |
|---|---|---|---|
| `std.hash.crc32` | CRC-32, as in gzip, zip and png | `u32` | `before`, the checksum of the preceding bytes. `from` and `to` for a part |
| `std.hash.crc32c` | CRC-32C (Castagnoli), as in iSCSI and ext4 | `u32` | the same as `crc32` |
| `std.hash.crc64` | CRC-64, as in xz | `u64` | the same as `crc32` |
| `std.hash.adler32` | Adler-32, as in zlib | `u32` | the same as `crc32`, with `before` 1 at the start |
| `std.hash.xxh64` | XXH64, used by Zstandard | `u64` | `seed`, and a `Hasher` |
| `std.hash.xxh3` | XXH3, the fastest and best mixed of these | `u64` from `of`, and `Wide(high, low)` from `of128` | `seed` |

For data in pieces, `xxh64.Hasher.new(seed = 0)` and `xxh3.Hasher.new(seed = 0)` take `push(&bytes, from = 0, to = int.max())`. `finish()` returns the checksum of everything so far, and `finish128()` of `xxh3` that of `of128`.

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
    crc32.of(&"<123456789>".bytes(), from = 1, to = 10) == 0xCBF43926
}
```

## std.hash.crc32c

```test
use std.hash.crc32c

test "in one piece and in two" {
    crc32c.of(&"123456789".bytes()) == 0xE3069283
    first := crc32c.of(&"12345".bytes())
    crc32c.of(&"6789".bytes(), before = first) == 0xE3069283
    crc32c.of(&"<123456789>".bytes(), from = 1, to = 10) == 0xE3069283
}
```

## std.hash.crc64

```test
use std.hash.crc64

test "in one piece and in two" {
    crc64.of(&"123456789".bytes()) == 0x995DC9BBDF1939FA
    first := crc64.of(&"12345".bytes())
    crc64.of(&"6789".bytes(), before = first) == 0x995DC9BBDF1939FA
    crc64.of(&"<123456789>".bytes(), from = 1, to = 10) == 0x995DC9BBDF1939FA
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
    adler32.of(&"Wikipedia".bytes(), to = 4) == first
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
test "in pieces" {
    mut hasher := xxh3.Hasher.new(seed = 7)
    hasher.push(&"a".bytes())
    hasher.push(&"xbcx".bytes(), 1, 3)
    hasher.finish() == xxh3.of(&"abc".bytes(), seed = 7)
    hasher.finish128() == xxh3.of128(&"abc".bytes(), seed = 7)
}
```

## std.hash.xxh64

```test
use std.hash.xxh64

test "at once and in pieces" {
    xxh64.of(&"abc".bytes()) == 0x44BC2CF5AD770999
    mut hasher := xxh64.Hasher.new()
    hasher.push(&"a".bytes())
    hasher.push(&"xbcx".bytes(), 1, 3)
    hasher.finish() == xxh64.of(&"abc".bytes())
}
test "another seed, another sum" {
    xxh64.of(&"abc".bytes(), seed = 1) != xxh64.of(&"abc".bytes())
}
```
