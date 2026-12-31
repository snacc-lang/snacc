# std.encoding.dotenv

Reads `.env` files. `std.encoding.dotenv.parse(&text)` returns a `Result(maps.Map(str, str), dotenv.Error)` that keeps the order of the file. When a name appears twice, the later value wins. The error has `line`, `column` and `problem`, as those of the other [formats](custom.md).

```parts
use std.encoding.dotenv

// What is set around the program wins over the file.
setting := (sys: &System, text: &str, name: str) -> Result(Option(str)) {
    file := dotenv.parse(text)?
    Ok(sys.env.get(name) is { Some(set) => Some(set), None => file.get(name).map((set) { set.copy() }) })
}
```

| Line | Value |
|---|---|
| `NAME=value`, `export NAME=value` | `value`, trimmed, and without anything after ` #` |
| `NAME='$x \n'` | taken literally |
| `NAME="a\nb"` | the escapes `\n`, `\r`, `\t`, `\\`, `\"` and `\$` are read, and no others |

A quoted value can span several lines. `$NAME` is not expanded.

## Example

```test
use std.encoding.dotenv

test "settings" {
    Ok(all) := dotenv.parse("PORT=80 # web\nNAME=\"a b\"\n") else => panic("unreadable")
    all.get("PORT") == Some("80") and all.get("NAME") == Some("a b")
    dotenv.parse("=") is Err(error) and error.str() == "1:1: expected a name, found `=`"
}
```
