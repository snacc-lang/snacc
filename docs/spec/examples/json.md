# std.encoding.json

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
