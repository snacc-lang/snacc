# std.hash.xxhash

```test
use std.hash.xxhash

test "at once and in pieces" {
    xxhash.of(&"abc".bytes()) == 0x44BC2CF5AD770999
    mut hasher := xxhash.Hasher.new()
    hasher.push!(&"a".bytes())
    hasher.push_slice!(&"xbcx".bytes(), 1, 3)
    hasher.finish() == xxhash.of(&"abc".bytes())
}
test "another seed, another sum" {
    xxhash.of(&"abc".bytes(), seed = 1) != xxhash.of(&"abc".bytes())
}
```
