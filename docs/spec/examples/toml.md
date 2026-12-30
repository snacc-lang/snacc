# std.encoding.toml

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
