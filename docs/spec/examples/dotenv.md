# std.encoding.dotenv

```test
use std.encoding.dotenv

test "settings" {
    Ok(all) := dotenv.parse("PORT=80 # web\nNAME=\"a b\"\n") else => panic("unreadable")
    all.get("PORT") == Some("80") and all.get("NAME") == Some("a b")
    dotenv.parse("=") is Err(error) and error.str() == "line 1: expected a name"
}
```
