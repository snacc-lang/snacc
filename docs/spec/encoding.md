# Bytes in other forms

Checksums, digests, compression, and bytes as text. For JSON see [json](json.md).

## std.sha256
`sha256.of(&bytes)` gives the `Digest` of a `List(u8)`: `"{digest}"` is its 64 hex digits, and `digest.bytes` an `Array(u8, 32)`. For what comes in pieces there is `Hasher`, with `new()`, `push!(&bytes)` and `finish()`, which gives the digest of all that came so far. `Digest.parse(&text)` reads the 64 digits again. `sha256.hmac(&key, &bytes)` is a digest that only who has the key can make. `==` takes the same time however much of one is right.

## std.hex
`hex.print(&bytes)` gives two hex digits for each byte, and `hex.parse(&text)` an `Option(List(u8))`.

## std.base64
`base64.print(&bytes)` and `base64.parse(&text)` do the same with four characters for three bytes. With `url = True` they write and read what addresses and file names want: `-` and `_` instead of `+` and `/`, and no `=` at the end. Only what `print` writes is read.

## std.compress
`compress.pack(&bytes)` gives a gzip file, and `compress.unpack(&bytes)` a `Result(List(u8), Error)`. The second argument is another `Format`: `Zlib`, or `Deflate` for the data alone, as in a zip file.

- `pack(&bytes, tries = 64)` looks at so many earlier places for each match. More takes longer and gets smaller.
- `unpack(&bytes, most = 1024 * 1024 * 1024)` refuses what gets larger, since a few bytes can stand for gigabytes.
- An `Error` is `Truncated`, `Invalid`, `WrongFormat(format)`, `WrongChecksum` or `TooLarge(most)`.

## std.crc32
`crc32.of(&bytes)` is the checksum of gzip, zip and png as a `u32`. `before` is that of the bytes in front, for what comes in pieces. It finds accidents, not forgeries: for those there is [sha256](#stdsha256).
