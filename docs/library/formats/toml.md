# std.encoding.toml

Reads TOML 1.0 straight into your types and writes them back, for config files and the like. You don't declare anything extra.

```parts
use std.encoding.toml

Server := (host: str, port: u16 = 80, @toml.Key("max-age") age: Option(int))
Config := (name: str, servers: List(Server) = [])

first := (src: str) -> Result(str) {
    config: Config = toml.parse(src)?
    Ok(toml.print(&config.servers[0])?)
}
```

| Function | Gives |
|---|---|
| `parse(src: str, depth: int = 128)` | `Result(T, toml.Error)`. `depth` limits how deeply tables, lists and dotted keys nest |
| `print(value: &T)` | `Result(str, toml.PrintError)`, a document. `T` is a record or a map |
| `value(of: &T)` | `Result(toml.Value, toml.PrintError)`. A `Value` or `Datetime` that no document can hold, such as month 13, is an error here and in `print` |
| `from(value: &toml.Value)` | `Result(T, toml.Error)` |

## How types map to TOML

Types work as they do with [JSON](json.md), with field defaults and the same attributes. `Key` and `Unknown` are the same types in both, so a `Key` name holds in either. `@toml.Ignored` skips unknown members.

| Type | TOML |
|---|---|
| a record, a tuple with names, `maps.Map(str, V)` | a table |
| a tuple without names, `List` | an array, or `[[headers]]` |
| `Option` | TOML has no `null`, so a `None` field is left out. A `None` anywhere else cannot be written |
| a variant without fields | its name |
| a variant with fields | a table with one key |
| `toml.Datetime` | any of the four kinds: offset datetime, local datetime, date, time |
| `date.Date` | an offset datetime, or a date, which means midnight UTC |
| `toml.Value` | anything: `String`, `Int`, `Real`, `Boolean`, `Datetime`, `Array`, `Table` |

**A `None` field with a non-`None` default comes back as the default** when you read the output again.

## Errors and output

An error gives the line, the column and the path to the value: `4:9: tasks[0]: unknown member titel, did you mean title?`. A path through a variant includes its name, as in `tasks[0].Rect.w`. A key given twice is an error, and so is a header that adds to an inline table or array.

`print` writes a table's plain pairs first, then its subtables under headers. It keeps no comments or layout from a document you read.

## Values of any shape

A `toml.Value` has `get(name: &str)`, which gives an `Option(&toml.Value)` member of a table, and `at(place: int)` for an item of an array.

A `Datetime` has `date`, `time` and `offset` in minutes, each an `Option`. `str()` formats it as RFC 3339, and `moment()` returns an `Option(date.Date)` when it names a point in time.

## Example

```test
use std.date
use std.encoding.toml

Server := (host: str, port: u16 = 80, @toml.Key("max-age") age: Option(int))
Config := (name: str, servers: List(Server) = [])

test "read" {
    read: Result(Config, toml.Error) = toml.parse("name = 'a'\n[[servers]]\nhost = 'b'\nmax-age = 60\n")
    read == Ok(Config("a", [Server("b", 80, Some(60))]))
}
test "write" {
    toml.print(&Config("a", [Server("b", 80, None)]))
        == Ok("name = \"a\"\n\n[[servers]]\nhost = \"b\"\nport = 80\n")
}
test "what is wrong, and where" {
    read: Result(Server, toml.Error) = toml.parse("host = 7")
    read is Err(error) and error.str() == "1:8: host: expected a string, found an integer"
}
test "any document" {
    whole: toml.Value = toml.parse("[server]\nports = [80]\nsince = 2026-01-02T03:04:05Z\n")?
    server := whole.get("server")?
    server.get("ports")?.at(0) is Some(Int(80))
    server.get("since") is Some(Datetime(at)) and at.moment() == Some(date.Date(2026, 1, 2, 3, 4, 5))
    ports: (ports: List(u16), since: toml.Datetime) = toml.from(server)?
    ports.since.str() == "2026-01-02T03:04:05Z"
    toml.value(&(a = 1))?.get("a") is Some(Int(1))
}
```
