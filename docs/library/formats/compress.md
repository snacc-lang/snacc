# std.compress

`compress.pack(&bytes)` gives a gzip file, and `compress.unpack(&bytes)` a `Result(List(u8), Error)`. The second argument is another `Format`: `Zlib`, `Deflate` for the data alone, as in a zip file, or `Zstd`, Zstandard, which is smaller and unpacks faster.

Many small texts that are like each other get much smaller with a `dictionary`: bytes that both sides have, with the likeliest at the end. It can be any text, as with `zstd -D`. `compress.Packer.new(compress.Zstd, dictionary = &shared)` prepares it once, and `packer.pack(&bytes)` packs each. `compress.unpack(&packed, compress.Zstd, dictionary = &shared)` needs the same one: without it zlib says `WrongDictionary`, and a Zstandard frame is `Invalid` or has the wrong checksum. Gzip has none.

What comes in pieces is packed by `compress.Encoder.new(compress.Gzip, tries = 8)`: `push!(&bytes)` gives bytes with which all that came so far can be unpacked, and `finish!()` the end of the stream.

- `pack(&bytes, tries = 64)` looks at so many earlier places for each match. More takes longer and gets smaller.
- `unpack(&bytes, most = 1024 * 1024 * 1024)` refuses what gets larger, since a few bytes can stand for gigabytes.
- An `Error` is `Truncated`, `Invalid`, `WrongFormat(format)`, `WrongChecksum` or `WrongDictionary` or `TooLarge(most)`.
- Gzip members and Zstandard frames that follow one another are unpacked into one, and skippable frames of Zstandard give nothing.
- A packed Zstandard frame says its size and has a checksum.
- Something else behind a whole file is `Invalid`.

## Example

```test
use std.compress
use std.lists
use std.strings

test "smaller, and back" {
    text := "again and again and again and again"
    packed := compress.pack(&text.bytes())
    packed.len() < 40
    compress.unpack(&packed) == Ok(text.bytes())
}
test "what is no gzip" {
    compress.unpack(&"plain".bytes()) == Err(compress.WrongFormat(compress.Gzip))
    zeros := compress.pack(&List.repeat(0, 1_000_000))
    compress.unpack(&zeros, most = 1000) == Err(compress.TooLarge(1000))
    compress.TooLarge(1000).str().has("1000")
}
test "the format of png" {
    packed := compress.pack(&"plain".bytes(), compress.Zlib)
    compress.unpack(&packed, compress.Zlib) == Ok("plain".bytes())
}
test "zstandard" {
    text := "again and again and again and again".bytes()
    packed := compress.pack(&text, compress.Zstd)
    compress.unpack(&packed, compress.Zstd) == Ok(text.copy())
    // Two frames in a row are one.
    mut both := packed.copy()
    both.extend!(&packed)
    mut twice := text.copy()
    twice.extend!(&text)
    compress.unpack(&both, compress.Zstd) == Ok(twice.copy())
}
test "a dictionary" {
    shared := "content-type: text/html, content-length: ".bytes()
    packer := compress.Packer.new(compress.Zstd, dictionary = &shared)
    for size in [12, 3400] {
        text := "content-length: {size}, content-type: text/html".bytes()
        packed := packer.pack(&text)
        packed.len() < 40
        compress.unpack(&packed, compress.Zstd, dictionary = &shared) == Ok(text.copy())
    }
}
```
