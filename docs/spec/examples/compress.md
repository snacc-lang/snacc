# std.compress

```test
use std.compress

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
}
test "the format of png" {
    packed := compress.pack(&"plain".bytes(), compress.Zlib)
    compress.unpack(&packed, compress.Zlib) == Ok("plain".bytes())
}
```
