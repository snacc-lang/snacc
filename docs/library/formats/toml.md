# std.encoding.toml

Reads TOML 1.0 into the types of a program, and writes them. There is nothing to declare.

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
| `parse(src: str, depth: int = 128)` | `Result(T, toml.Error)`. `depth` is how far tables, lists and the names of a dotted key may stand in each other |
| `print(value: &T)` | `Result(str, toml.PrintError)`, a document. `T` is a record or a map |
| `value(of: &T)` | `Result(toml.Value, toml.PrintError)`. A `Value` or a `Datetime` that no document can hold, such as month 13, is an error here and in `print` |
| `from(value: &toml.Value)` | `Result(T, toml.Error)` |

Types are read and written as with [JSON](json.md), with the same attributes: `Key` is one for both, so a name that is given holds in either, and so is `Unknown`, `@toml.Ignored`. Defaults are those of the fields.

| Type | TOML |
|---|---|
| a record, a tuple with names, `maps.Map(str, V)` | a table |
| a tuple without names, `List` | an array, or `[[headers]]` |
| `Option` | TOML has no `null`: a field that is `None` is left out, and one that is `None` anywhere else cannot be written |
| a variant without fields, one with fields | its name, a table with one key |
| `toml.Datetime` | any of the four kinds: an offset datetime, a local one, a date, a time |
| `date.Date` | an offset datetime, or a date, which is its midnight in UTC |
| `toml.Value` | anything: `String`, `Int`, `Real`, `Boolean`, `Datetime`, `Array`, `Table` |

Since `None` is left out, a field with a default other than `None` gets the default when it is read again.

An error has the line, the column and the way to the value: `4:9: tasks[0]: unknown member titel, did you mean title?`. The way through a variant has its name, as in `tasks[0].Rect.w`. A key that is given twice is one, and so is a header that adds to an inline table or an array.

A written document has the plain pairs of a table first, then its tables under headers. Comments and the layout of a document that was read are not kept.

## A document of any shape
`get(name: &str)` gives `Option(&toml.Value)`, a member of a table, and `at(place: int)` an item of an array. A `Datetime` has `date`, `time` and `offset` in minutes, each an `Option`, `str()` as RFC 3339 has it, and `moment()`, an `Option(date.Date)`, when it names a moment.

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
