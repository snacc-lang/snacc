# std.encoding.csv

CSV as RFC 4180 has it: rows from any reader, one at a time, and records by the names in the header.

```parts
use std.encoding.csv
use std.fs

Task := (id: int, title: str, @csv.Key("due date") due: Option(str), done: bool = False)

count := (file: &fs.File) -> Result(int) {
    mut tasks: csv.Records(Task, fs.File) = csv.records(file)
    mut n := 0
    for task in tasks { if not task?.done { n += 1 } }
    Ok(n)
}
```

| Function | Gives |
|---|---|
| `rows(from: &R)` | `csv.Rows(R)`: each row is a `Result(List(str), csv.Error)` |
| `records(from: &R)` | `csv.Records(T, R)`: each row behind the header as a `Result(T, csv.Error)` |
| `parse(src: str)` | `Result(List(T), csv.Error)`. A `List(List(str))` is every line, the header among them |
| `print(records: &List(T))` | `str` with a header, or for `List(List(str))` the lines alone |

All take `separator: u8 = ','` and `quote: u8 = '"'`. `rows` and `records` take `most: int` too, the bytes that one row may have, 16 MB unless said.

- A line ends with CRLF or LF. What is printed ends with CRLF.
- A field that begins with the quote goes to the next single one, with line ends and separators in it, and two quotes are one. A quote anywhere else is an error, and so is something behind the closing one.
- Every row has as many fields as the first. One that has not is an error with its line, and the next one is read. After any other error nothing follows.
- An empty line is a row of one empty field. A byte order mark at the start is passed over.
- `rows.line()` is the line on which the last row began, and `rows.stop!()` ends it early.

## Records
A column belongs to the field of the same name, or of `@csv.Key`, the attribute that JSON and TOML have. A column that no field has is an error, unless the type is `@csv.Ignored`. A column that is not there gives the field its default, or `None`, and a field with neither is an error at the header.

| Field | Cell |
|---|---|
| `str` | as it stands |
| integers, floats, `date.Date` | as `parse` of the type reads it |
| `bool` | `true` or `false` |
| variants without fields | the name of one |
| `Option` | empty for `None`, so `Some("")` comes back as `None` |

An error says the line, the name of the column and what was expected: `3:1: count: expected an integer of type int, found `x``. The column of an error in a record is 1.

## Example

```test
use std.encoding.csv
use std.testing

Task := (id: int, title: str, done: bool = False, @csv.Key("due date") due: Option(str))

test "records from a text" {
    read: Result(List(Task), csv.Error) = csv.parse("id,title,due date\r\n1,\"a, b\",\r\n")
    read == Ok([Task(1, "a, b", due = None)])
}
test "lines of strings, and another separator" {
    read: Result(List(List(str)), csv.Error) = csv.parse("a;'b;c'\n", separator = ';', quote = '\'')
    read == Ok([["a", "b;c"]])
}
test "write" {
    csv.print(&[Task(1, "say \"hi\"", True, Some("may"))])
        == "id,title,done,due date\r\n1,\"say \"\"hi\"\"\",true,may\r\n"
}
test "what is wrong, and where" {
    read: Result(List(Task), csv.Error) = csv.parse("id,title\nx,a\n")
    read is Err(error) and error.str() == "2:1: id: expected an integer of type int, found `x`"
}
test "from a reader" {
    from := testing.input("id,title\n1,a\n2,\"b\nc\"\n")
    mut rows := csv.rows(&from)
    for row in &mut rows { row is Ok(_) }
    rows.line() == 3
    again := testing.input("id,title\n7,a\n")
    mut tasks: csv.Records(Task, testing.Input) = csv.records(&again)
    tasks.next!() is Some(Ok(task)) and task.id == 7
    tasks.next!() is None
}
```
