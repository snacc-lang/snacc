# std.encoding.json

Reads JSON straight into your types and writes them back. You don't declare anything extra.

```parts
use std.encoding.json

Task := (id: int, title: str, tags: List(str) = [], due: Option(int))

done := (src: str) -> Result(str) {
    mut tasks: List(Task) = json.parse(src)?
    _ = tasks.pop()
    Ok(json.print(&tasks, indent = 2)?)
}
```

| Function | Gives |
|---|---|
| `parse(src: str, depth: int = 128)` | `Result(T, json.Error)`, where `T` is the type you expect. `depth` limits how deeply lists and objects nest; each level takes some of the stack, so raise it only as far as you need |
| `print(value: &T, indent: int = 0)` | `Result(str, json.PrintError)`. With no indent it is one line without spaces. A NaN, an infinity or a string that is not UTF-8 is an error with the path to it, `[0].title: invalid UTF-8` |
| `value(of: &T)` | `Result(json.Value, json.PrintError)`, what `print` would write, as a value |
| `from(value: &json.Value)` | `Result(T, json.Error)`. Use it when you only learn the type while reading, such as from a `kind` member |

## How types map to JSON

| Type | JSON |
|---|---|
| a record, a tuple with names | an object. Members come in any order, and a missing one gets its default |
| a tuple without names, `List` | a list |
| `Option` | the value or `null`, or left out. An `Option` in an `Option` is refused, since there is only one `null` |
| a variant without fields | its name, `"Up"` |
| a variant with fields | an object with one member: `{"Move": {"x": 1}}`, `{"Left": 3}` for one field without a name, `{"Both": [1, 2]}` for several |
| `maps.Map(str, V)` | an object |
| `big.Int`, `big.Decimal` | a number with all its digits |
| `date.Date` | an RFC 3339 string, `"2026-01-02T00:00:00Z"`. A day without a time is read too |
| `json.Value` | anything: `Null`, `Bool`, `Number` with its digits as written, `String`, `Array`, `Object` |
| `json.Raw` | any JSON kept as written. `read()` parses it later into the type you ask for, and `str()` returns the text |

A type with a function, an `any`, or private fields of another file is a compile error.

## Names, unknown members and None

- `@json.Key("user-id")` on a field or variant sets its JSON name. [TOML](toml.md), [CSV](csv.md) and [your own formats](custom.md) use the same attribute. Two with one name are a compile error.
- A member that no field has is an error, and so is one that appears twice. `@json.Ignored` on a type skips unknown members.
- `None` is written as `null`. `@json.Omitted` on an `Option` field leaves it out, and on a type it does so for each of its `Option` fields. On any other field it is refused.

## Errors

An error gives the line, the column and the path to the value: `3:14: [0].title: expected a string, found a number`. A name with more than letters, digits, `_` and `-` is quoted and escaped in the path, as in `["a b"]`, so an error never sends raw input to your terminal. A byte order mark at the start is skipped.

## Values of any shape
These look inside a `json.Value`. Each returns `None` when there is nothing there, or when the value is not an object or a list.

| Function | Gives |
|---|---|
| `get(name: &str)` | `Option(&Value)`, a member of an object |
| `at(place: int)` | `Option(&Value)`, an item of a list |
| `pointer(way: &str)` | `Option(&Value)` at a JSON Pointer (RFC 6901) like `"/tasks/0/title"` |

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
