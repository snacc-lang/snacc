# Bytes in other forms

Integers in bytes, checksums, compression, and bytes as text. For JSON see [json](json.md), for [a format of your own](formats.md) `std.encoding.record`, for hashes [crypto](crypto.md).

## std.encoding.binary
Integers in bytes, of any type of [integers](values.md#integers): the width is that of the type.

| Function | Does |
|---|---|
| `read(&bytes, at)` | gives the integer that begins there |
| `get(&bytes, at)` | the same as an `Option`, `None` where not all of it is there |
| `put(&mut bytes, at, value)` | puts one where others stood |
| `push(&mut bytes, value)` | adds one at the end |

The low byte comes first. With `binary.Big` as the last argument the high byte does, as in most protocols. A place where not all of its bytes are there panics.

## std.encoding.hex
`hex.print(&bytes)` gives two hex digits for each byte, and `hex.parse(&text)` an `Option(List(u8))`.

## std.encoding.base64
`base64.print(&bytes)` and `base64.parse(&text)` do the same with four characters for three bytes. With `url = True` they write and read what addresses and file names want: `-` and `_` instead of `+` and `/`, and no `=` at the end. Only what `print` writes is read.

## std.encoding.utf16
UTF-16 in bytes, of the `Order` of `std.encoding.binary`, with the low byte first when nobody says otherwise. A byte order mark at the start of what is read goes before that, and is no part of the text.

| Function | Gives |
|---|---|
| `parse(&bytes, order = Little)` | `Result(str, utf16.Error)`. The error has `at`, where half of a pair stands alone or a last byte is left over |
| `lossy(&bytes, order = Little)` | `str`, with U+FFFD for each of those |
| `print(&text, order = Little, marked = False)` | `Result(List(u8), utf16.Error)`, with a byte order mark if `marked`. The error is where the text is no UTF-8 |
| `order(&bytes)` | `Option(Order)`, what a byte order mark at the start says |

## std.compress
`compress.pack(&bytes)` gives a gzip file, and `compress.unpack(&bytes)` a `Result(List(u8), Error)`. The second argument is another `Format`: `Zlib`, `Deflate` for the data alone, as in a zip file, or `Zstd`, Zstandard, which is smaller and unpacks faster.

Many small texts that are like each other get much smaller with a `dictionary`: bytes that both sides have, with the likeliest at the end. It can be any text, as with `zstd -D`. `compress.Packer.new(compress.Zstd, dictionary = &shared)` prepares it once, and `packer.pack(&bytes)` packs each. `compress.unpack(&packed, compress.Zstd, dictionary = &shared)` needs the same one: without it zlib says `WrongDictionary`, and a Zstandard frame is `Invalid` or has the wrong checksum. Gzip has none.

What comes in pieces is packed by `compress.Encoder.new(compress.Gzip, tries = 8)`: `push!(&bytes)` gives bytes with which all that came so far can be unpacked, and `finish!()` the end of the stream.

- `pack(&bytes, tries = 64)` looks at so many earlier places for each match. More takes longer and gets smaller.
- `unpack(&bytes, most = 1024 * 1024 * 1024)` refuses what gets larger, since a few bytes can stand for gigabytes.
- An `Error` is `Truncated`, `Invalid`, `WrongFormat(format)`, `WrongChecksum` or `WrongDictionary` or `TooLarge(most)`.
- Gzip members and Zstandard frames that follow one another are unpacked into one, and skippable frames of Zstandard give nothing.
- A packed Zstandard frame says its size and has a checksum.
- Something else behind a whole file is `Invalid`.

## std.hash
`hash.of(&x)` gives one `int` for any value that `==` can compare, the same for two that are equal: [equality](values.md#equality). It is for tables in memory, and another release may give another number. What is kept or sent takes one of the sums below.

Sums that find accidents, not forgeries: for those there is [std.crypto](hashes.md). Each is a module of its own, and `of(&bytes)` gives the sum of a `List(u8)`.

| Module | Is | Gives | Also |
|---|---|---|---|
| `std.hash.crc32` | CRC-32 of gzip, zip and png | `u32` | `before`: that of the bytes in front. `of_slice(&bytes, from, to)` is that of a part |
| `std.hash.crc32c` | CRC-32C of Castagnoli, as iSCSI and ext4 have it | `u32` | the same as `crc32` |
| `std.hash.crc64` | CRC-64 of xz | `u64` | the same as `crc32` |
| `std.hash.adler32` | Adler-32 of zlib | `u32` | `before`, 1 at the start |
| `std.hash.xxh64` | XXH64, the checksum of Zstandard | `u64` | `seed`, and a `Hasher` |
| `std.hash.xxh3` | XXH3, the fastest and best mixed of them | `u64` from `of`, and `Wide(high, low)` from `of128` | `seed` |

What comes in pieces goes to `xxh64.Hasher.new(seed = 0)`: `push!(&bytes)`, or `push_slice!(&bytes, from, to)` for a part of a list, and `finish()`, which gives the sum of all that came so far.
