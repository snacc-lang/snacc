# std.crypto.pem

```test
use std.crypto.pem

test "read and written" {
    text := "a note for people\n-----BEGIN THING-----\nAQID\n-----END THING-----\n"
    blocks := pem.parse(text)?
    blocks[0].label == "THING" and blocks[0].bytes == [1, 2, 3]
    blocks[0].str() == "-----BEGIN THING-----\nAQID\n-----END THING-----\n"
    pem.parse("nothing")? == []
    pem.parse("-----BEGIN THING-----\nAQID\n") is None
}
```
