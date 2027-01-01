# std.compress

Compresses and decompresses bytes with DEFLATE, zlib, gzip and Zstandard. `compress.pack(&bytes)` makes gzip data, and `compress.unpack(&bytes)` returns a `Result(List(u8), Error)`.

The second argument picks another `Format`:

| Format | Is |
|---|---|
| `Gzip` | the default |
| `Zlib` | DEFLATE in a zlib wrapper |
| `Deflate` | the raw data, as inside a zip file |
| `Zstd` | Zstandard, which compresses smaller and unpacks faster |

## Packing and unpacking

- `pack(&bytes, tries = 32)` searches that many earlier positions for each match. More is slower and smaller, up to 63. With 1 or 2 it takes the first match it finds, which is more than twice as fast and about a tenth larger.
- `unpack(&bytes, most = 1024 * 1024 * 1024)` refuses output larger than `most`, since a few bytes can expand to gigabytes.
- Gzip members and Zstandard frames that follow one another unpack into one result. Skippable Zstandard frames add nothing.
- Other data after a complete file is `Invalid`, or `Truncated` when it is too short to tell.
- A packed Zstandard frame records its size and has a checksum.
- An `Error` is `Truncated`, `Invalid`, `WrongFormat(format)`, `WrongChecksum`, `WrongDictionary`, `TooLarge(most)` or, from a `Decoder`, `WideWindow(window, most)`.

## Streaming

For data that arrives in pieces, use `compress.Encoder.new(compress.Gzip, tries = 8)`. `push(&bytes)` returns output from which everything pushed so far can be unpacked, and `finish()` returns the end of the stream.

The other way, `compress.Decoder.new(from, compress.Gzip)` takes any `io.Reader` and is one, so it goes into `io.lines` or `tar.Reader` without holding either side in memory. It takes `most` and `dictionary` as `unpack` does, and `window`: how far back Zstandard may look, which is what has to be held, up to three times. The default of 8 MiB fits all that `zstd` writes up to level 19. For `--ultra` and `--long` take `128 * 1024 * 1024`. `read` gives what was flushed as soon as it came. Wrong data is an `io.Error` of kind `io.Corrupt`, more than `most` bytes or a wider window one of kind `io.TooLong`, and both stay. An error of `from` is passed on.

## Dictionaries

Many small, similar inputs compress much better with a `dictionary`: bytes that both sides have, with the most likely content at the end. Any text works, as with `zstd -D`. Gzip has no dictionaries, so name another format; a dictionary with the default panics.

`compress.Packer.new(compress.Zstd, dictionary = &shared)` prepares it once, and `packer.pack(&bytes)` packs each input. `compress.unpack(&packed, compress.Zstd, dictionary = &shared)` needs the same dictionary. Without it, zlib reports `WrongDictionary`, and a Zstandard frame is `Invalid` or fails its checksum.

## Example

```test
use std.compress
use std.io
use std.lists
use std.strings
use std.testing

test "smaller, and back" {
    text := "again and again and again and again"
    packed := compress.pack(&text.bytes())
    packed.len() < 40
    compress.unpack(&packed) == Ok(text.bytes())
}
test "lines out of packed data" {
    packed := compress.pack(&"one\ntwo".bytes(), compress.Zstd)
    from := compress.Decoder.new(testing.input(str.from(&packed)), compress.Zstd)
    mut lines := io.lines(&from)
    lines.next() == Some(Ok("one"))
    lines.next() == Some(Ok("two"))
    lines.next() == None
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
    both.extend(&packed)
    mut twice := text.copy()
    twice.extend(&text)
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
