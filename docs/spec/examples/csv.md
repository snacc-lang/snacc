# std.encoding.csv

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
