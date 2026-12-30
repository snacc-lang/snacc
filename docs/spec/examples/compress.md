# std.compress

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
