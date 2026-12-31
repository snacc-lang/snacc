# std.hash.xxh64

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
