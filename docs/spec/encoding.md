# Bytes in other forms

Checksums, digests, compression, and bytes as text. For JSON see [json](json.md).

## std.sha256
`sha256.of(&bytes)` gives the `Digest` of a `List(u8)`: `"{digest}"` is its 64 hex digits, and `digest.bytes` an `Array(u8, 32)`. For what comes in pieces there is `Hasher`, with `new()`, `push!(&bytes)` and `finish()`, which gives the digest of all that came so far. `Digest.parse(&text)` reads the 64 digits again. `sha256.hmac(&key, &bytes)` is a digest that only who has the key can make. `==` takes the same time however much of one is right.

## std.hex
`hex.print(&bytes)` gives two hex digits for each byte, and `hex.parse(&text)` an `Option(List(u8))`.

## std.base64
`base64.print(&bytes)` and `base64.parse(&text)` do the same with four characters for three bytes. With `url = True` they write and read what addresses and file names want: `-` and `_` instead of `+` and `/`, and no `=` at the end. Only what `print` writes is read.

## std.compress
`compress.pack(&bytes)` gives a gzip file, and `compress.unpack(&bytes)` a `Result(List(u8), Error)`. The second argument is another `Format`: `Zlib`, `Deflate` for the data alone, as in a zip file, or `Zstd`, Zstandard, which is smaller and unpacks faster.

- `pack(&bytes, tries = 64)` looks at so many earlier places for each match. More takes longer and gets smaller.
- `unpack(&bytes, most = 1024 * 1024 * 1024)` refuses what gets larger, since a few bytes can stand for gigabytes.
- An `Error` is `Truncated`, `Invalid`, `WrongFormat(format)`, `WrongChecksum` or `TooLarge(most)`.
- Gzip members and Zstandard frames that follow one another are unpacked into one, and skippable frames of Zstandard give nothing.
- A packed Zstandard frame says its size and has a checksum. One that asks for a dictionary is `Invalid`.

## std.hash
Sums that find accidents, not forgeries: for those there is [sha256](#stdsha256). Each is a module of its own, and `of(&bytes)` gives the sum of a `List(u8)`.

| Module | Is | Gives | Also |
|---|---|---|---|
| `std.hash.crc32` | CRC-32 of gzip, zip and png | `u32` | `before`: that of the bytes in front |
| `std.hash.adler32` | Adler-32 of zlib | `u32` | `before`, 1 at the start |
| `std.hash.xxhash` | XXH64, the checksum of Zstandard | `u64` | `seed`, and a `Hasher` |
| `std.hash.xxh3` | XXH3, the fastest and best mixed of them | `u64` from `of`, and `Wide(high, low)` from `of128` | `seed` |

What comes in pieces goes to `xxhash.Hasher.new(seed = 0)`: `push!(&bytes)`, or `push_slice!(&bytes, from, to)` for a part of a list, and `finish()`, which gives the sum of all that came so far.
