# std.encoding.json

Reads JSON into the types of a program, and writes them. There is nothing to declare.

```parts
use std.encoding.json

Task := (id: int, title: str, tags: List(str) = [], due: Option(int))

done := (src: str) -> Result(str) {
    mut tasks: List(Task) = json.parse(src)?
    _ = tasks.pop!()
    Ok(json.print(&tasks, indent = 2)?)
}
```

| Function | Gives |
|---|---|
| `parse(src: str, depth: int = 128)` | `Result(T, json.Error)`, where `T` is what is expected. `depth` is how far lists and objects may stand in each other |
| `print(value: &T, indent: int = 0)` | `Result(str, json.PrintError)`, without an indent on one line and without spaces. A NaN, an infinity and a string that is not UTF-8 are an error with the way to them, `[0].title: invalid UTF-8` |
| `value(of: &T)` | `Result(json.Value, json.PrintError)`, what `print` would write, as a value |
| `from(value: &json.Value)` | `Result(T, json.Error)`, for a value whose type only shows on the way: `kind` first, then the rest |

| Type | JSON |
|---|---|
| a record, a tuple with names | an object. Members come in any order, and one that is left out gets its default |
| a tuple without names, `List` | a list |
| `Option` | the value or `null`, and it can be left out. An `Option` in an `Option` is refused, since there is only one `null` |
| a variant without fields | its name, `"Up"` |
| a variant with fields | an object with one member: `{"Move": {"x": 1}}`, `{"Left": 3}` for one field without a name, `{"Both": [1, 2]}` for several |
| `maps.Map(str, V)` | an object |
| `date.Date` | its text of RFC 3339, `"2026-01-02T00:00:00Z"`; a day alone is read too |
| `json.Value` | anything: `Null`, `Bool`, `Number` with the digits as they are, `String`, `Array`, `Object` |

`@json.Key("user-id")` in front of a field or a variant is its name in JSON, and in [TOML](toml.md) and [CSV](csv.md), which have the same attribute, and so has [a format of your own](custom.md). Two with one name are refused while compiling. A member that no field has is an error, as is one that is given twice. `@json.Ignored` in front of a type leaves the unknown ones out.

An `Option` that is `None` is written as `null`. `@json.Omitted` in front of the field leaves it out, and in front of a type each such field of it. A field that is no `Option` is refused there.

A byte order mark at the start is passed over. The error says the line, the column and the way through the value: `3:14: [0].title: expected a string, found a number`. A name in it that is more than letters, digits, `_` and `-` stands in quotes with escapes, `["a b"]` on the way, so an error never sends a terminal what the source holds. A type with a function, an `any`, or fields that only its own file sees is refused while compiling.

## Any JSON
A `json.Value` is looked into with these. Each is `None` when nothing stands there, or when the value is no object or no list.

| Function | Gives |
|---|---|
| `get(name: &str)` | `Option(&Value)`, a member of an object |
| `at(place: int)` | `Option(&Value)`, an item of a list |
| `pointer(way: &str)` | `Option(&Value)`, what stands at the end of a way like `"/tasks/0/title"`, as RFC 6901 has it |

```parts
use std.encoding.json

port := (settings: &json.Value) -> Option(int) {
    found := settings.pointer("/servers/0/port")?
    json.from(found).ok()
}
```

## Example

```test
use std.encoding.json

Server := (host: str, port: int = 80, @json.Key("max-age") age: Option(int))

test "read" {
    read: Result(Server, json.Error) = json.parse("\{\"host\": \"a.org\", \"max-age\": 60\}")
    read == Ok(Server("a.org", 80, Some(60)))
}
test "write" {
    json.print(&Server("a.org", 80, None)) == Ok("\{\"host\":\"a.org\",\"port\":80,\"max-age\":null\}")
    json.print(&[1, 2], indent = 2) == Ok("[\n  1,\n  2\n]")
}
test "what is wrong, and where" {
    read: Result(Server, json.Error) = json.parse("\{\"host\": 7\}")
    read is Err(error) and error.str() == "1:10: host: expected a string, found a number"
}
Note := (id: int, @json.Omitted due: Option(int))
test "a field that is left out" {
    json.print(&[Note(1, None), Note(2, Some(9))])
        == Ok("[\{\"id\":1\},\{\"id\":2,\"due\":9\}]")
}
@json.Ignored
Name := (name: str)
test "members that nothing asks for" {
    read: Result(Name, json.Error) = json.parse("\{\"name\": \"a\", \"other\": 1\}")
    read == Ok(Name("a"))
}
test "any JSON" {
    whole: json.Value = json.parse("\{\"tasks\": [\{\"id\": 4\}]\}")?
    found := whole.pointer("/tasks/0/id")?
    json.from(found) == Ok(4)
    json.value(&[4])? == json.Array([found.copy()])
}
test "an inside that is read later, by its type" {
    sent: (kind: str, inside: json.Raw) = json.parse("\{\"kind\": \"server\", \"inside\": \{\"host\": \"a.org\"\}\}")?
    sent.kind == "server"
    sent.inside.read() == Ok(Server("a.org", 80, None))
}
```
