# std.encoding.csv

CSV as in RFC 4180. Read rows one at a time from any reader, or decode each row into your own type by the names in the header.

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
| `rows(from: &R)` | `csv.Rows(R)`, where each row is a `Result(List(str), csv.Error)` |
| `records(from: &R)` | `csv.Records(T, R)`, where each row after the header is a `Result(T, csv.Error)` |
| `parse(src: str)` | `Result(List(T), csv.Error)`. A `List(List(str))` gets every line, the header included |
| `print(records: &List(T))` | `str` with a header. For `List(List(str))`, just the lines |
| `writer(to: &W)` | `Result(csv.Writer(T, W), io.Error)`, which has the header out. `write(&record)` adds one line |

All take `separator: u8 = ','` and `quote: u8 = '"'`. Each `write` is one write of `to`, so put an [`io.buffered`](../system/io.md) under it for many records. `rows` and `records` also take `most: int`, the largest row in bytes, 16 MB by default.

`rows.line()` is the line on which the last row began, and `rows.stop()` ends the reading early.

## Syntax

- A line ends with CRLF or LF. Printed lines end with CRLF.
- A quoted field can contain separators and line ends, and two quotes in it mean one. A quote anywhere else is an error, and so is text after the closing quote.
- An empty line is a row with one empty field.
- A byte order mark at the start is skipped.
- Every row has as many fields as the first. A row that doesn't is an error with its line number, and reading goes on with the next. Any other error ends the reading.

## Records
A column goes to the field with the same name, or with that name in `@csv.Key`, the same attribute that JSON and TOML use.

- A column with no field is an error, unless the type is `@csv.Ignored`.
- A missing column gives the field its default, or `None`. A field with neither is an error at the header.

| Field | Cell |
|---|---|
| `str` | the text as it is |
| integers, floats, `big.Int`, `big.Decimal`, `date.Date` | what the type's `parse` reads |
| `bool` | `true` or `false` |
| variants without fields | the name of one |
| `Option` | empty for `None`, so `Some("")` comes back as `None` |

An error gives the line, the column name and what was expected: `3:1: count: expected an integer of type int, found `x``. In a record the column number is always 1.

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
test "write one by one" {
    out := testing.output()
    mut tasks: csv.Writer(Task, testing.Output) = csv.writer(&out)?
    tasks.write(&Task(1, "a", due = None))?
    out.str() == "id,title,done,due date\r\n1,a,false,\r\n"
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
    tasks.next() is Some(Ok(task)) and task.id == 7
    tasks.next() is None
}
```
