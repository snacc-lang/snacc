# std.encoding.dotenv

`std.encoding.dotenv.parse(&text)` gives a `Result(maps.Map(str, str), dotenv.Error)` with the settings in their order; the later of two with one name counts.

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
| `NAME=value`, `export NAME=value` | `value`, without blanks around it and without what stands behind ` #` |
| `NAME='$x \n'` | taken as it stands |
| `NAME="a\nb"` | `\n`, `\r`, `\t`, `\\`, `\"` and `\$` are read; no other escape is taken |

A quoted value may run over several lines. Nothing is put in for `$NAME`.

## Example

```test
use std.encoding.dotenv

test "settings" {
    Ok(all) := dotenv.parse("PORT=80 # web\nNAME=\"a b\"\n") else => panic("unreadable")
    all.get("PORT") == Some("80") and all.get("NAME") == Some("a b")
    dotenv.parse("=") is Err(error) and error.str() == "line 1: expected a name"
}
```
