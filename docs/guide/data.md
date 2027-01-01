# Data

## JSON in and out
The type says what is read and written. A missing field takes its default, and `None` for an `Option`. More in [json](../library/formats/json.md).

```test
use std.encoding.json

User := (name: str, admin: bool = False, mail: Option(str))

test "read and write" {
    read: Result(User, json.Error) = json.parse("\{\"name\": \"ada\"\}")
    read == Ok(User("ada", False, None))
    json.print(&User("bo", True, None)) == Ok("\{\"name\":\"bo\",\"admin\":true,\"mail\":null\}")
}
test "what is wrong, and where" {
    read: Result(User, json.Error) = json.parse("\{\"name\": 7\}")
    read is Err(why) and why.str() == "1:10: name: expected a string, found a number"
}
```

`{` in a string starts an expression, so a literal brace is `\{`. When the shape is not known, read a `json.Value` and use `pointer("/a/0")`. A `Value` in a string shows which case it is, `String("ada")`, so to show what is in it, match it:

```test
use std.encoding.json

text := (value: &json.Value) -> str {
    value is {
        String(s) => s.copy()
        Null => ""
        _ => json.print(value).or("")
    }
}

test "one cell of a table" {
    text(&json.String("ada")) == "ada" and text(&json.Bool(True)) == "true"
}
```

## A config file in TOML
```test
use std.encoding.toml

Server := (host: str, port: u16 = 80)
Config := (name: str, servers: List(Server) = [])

test "read" {
    read: Result(Config, toml.Error) = toml.parse("name = 'a'\n[[servers]]\nhost = 'b'\n")
    read == Ok(Config("a", [Server("b", 80)]))
}
```

With a file it is `config: Config = toml.parse(&fs.read_str(&sys.fs, "app.toml")?)?`.

## CSV
The header names the fields.

```test
use std.encoding.csv

Row := (id: int, title: str, done: bool = False)

test "rows" {
    read: Result(List(Row), csv.Error) = csv.parse("id,title\n1,\"tea, green\"\n")
    read == Ok([Row(1, "tea, green")])
    csv.print(&[Row(2, "milk", True)]) == "id,title,done\r\n2,milk,true\r\n"
}
```

A large file is read record by record with `csv.records`: [CSV](../library/formats/csv.md).

## Regular expressions
The syntax is that of RE2, and a search takes linear time. A pattern in the source is compiled while building, so a wrong one stops the build. One that comes from outside goes through `regex.parse`.

```test
use std.regex

pair := regex.new("(?<key>\\w+)=(?<value>\\d+)")

test "find, take apart, replace" {
    pair.is_match("a=1")
    line := "port=80"
    Some(found) := pair.captures(line) else => panic("no match")
    found.named("key") == Some("port") and found.named("value") == Some("80")
    pair.count("a=1 b=2") == 2
    pair.replace("a=1", "$value=$key") == "1=a"
    regex.parse("(a") is Err(_)
}
```

## Dates and times
A moment is an `int`: nanoseconds since 1970, which `sys.clock.now()` gives. `std.date` turns it into a date in UTC, and [`std.date.zones`](../library/time/zones.md) into local time.

```test
use std.date
use std.time

test "dates" {
    day := date.Date(2026, 12, 31, 18, 30)
    day.str() == "2026-12-31T18:30:00Z"
    day.weekday() == date.Thursday
    date.parse("2026-12-31T18:30:00Z") == Ok(day)
    // Days that a month does not have carry over.
    date.from_unix(date.Date(2026, 12, 32).unix().or(0)).str() == "2027-01-01T00:00:00Z"
    time.print(90 * time.second) == "1m30s"
}
```

`date.from_unix(sys.clock.now())` is now.

## Count words
```
use std.lists
use std.maps
use std.sort
use std.strings

main := (sys: System) {
    mut counts: maps.Map(str, int) = maps.Map.new()
    for word in "to be or not to be".words() { counts.entry!(word, 0) += 1 }

    mut all := counts.pairs().list()
    all.sort_by!((a, b) {
        (_, x) := a
        (_, y) := b
        x > y
    })
    for (word, count) in all.slice(0, 2) { sys.stdout.print("{count} {word}") }
}
```
```output
2 to
2 be
```

A map keeps the order in which the keys came.
