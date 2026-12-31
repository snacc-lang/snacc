# JSON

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

`@json.Key("user-id")` in front of a field or a variant is its name in JSON, and in [TOML](toml.md) and [CSV](csv.md), which have the same attribute, and so has [a format of your own](formats.md). Two with one name are refused while compiling. A member that no field has is an error, as is one that is given twice. `@json.Ignored` in front of a type leaves the unknown ones out.

An `Option` that is `None` is written as `null`. `@json.Omitted` in front of the field leaves it out, and in front of a type each such field of it. A field that is no `Option` is refused there.

A byte order mark at the start is passed over. The error says the line, the column and the way through the value: `3:14: [0].title: expected a string, found a number`. A name in it that is more than letters, digits, `_` and `-` stands in quotes with escapes, `["a b"]` on the way, so an error never sends a terminal what the source holds. A type with a function, an `any`, or fields that only its own file sees is refused while compiling.

## Several documents
`std.encoding.json.stream` reads documents that stand one after the other, as in JSON Lines or as programs print them, parted by blanks or by nothing. Only the one that is read is held, so the stream may be larger than memory.

```parts
use std.encoding.json
use std.encoding.json.stream

Task := (id: int)

largest := (sys: &System) -> Result(int) {
    mut all := stream.documents(&sys.stdin, max = 1_000_000)
    mut out := 0
    while all.next!() is Some(got) {
        task: Task = got?
        if task.id > out { out = task.id }
    }
    Ok(out)
}
```

| Function | Gives |
|---|---|
| `stream.documents(from: &R, max = int.max())` | the documents of anything with `read`: standard input, a file, a connection. One of more than `max` bytes is an error |
| `next!()` | `Option(Result(T, stream.Error))`, the next one as a `T`. The line of an error counts from the start of the stream |
| `text!()` | `Option(Result(str, stream.Error))`, the next one as it is written, for who reads it another way |
| `stream.parse_all(text)` | `Result(List(T), json.Error)`, every document of a string |

It ends behind the first error.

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
