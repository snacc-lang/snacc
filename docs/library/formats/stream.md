# std.encoding.json.stream

Reads many JSON documents in a row, as in JSON Lines or the output of a program. Whitespace between them is optional. Only the current document is held in memory, so the stream can be larger than memory.

```parts
use std.encoding.json
use std.encoding.json.stream

Task := (id: int)

largest := (sys: &System) -> Result(int) {
    mut all := stream.documents(&sys.stdin, most = 1_000_000)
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
| `stream.documents(from: &R, most = int.max())` | the documents from anything with `read`, such as stdin, a file or a connection. A document over `most` bytes is an error |
| `next!()` | `Option(Result(T, stream.Error))`, the next document as a `T`. Line numbers in errors count from the start of the stream |
| `text!()` | `Option(Result(str, stream.Error))`, the next document as written, if you want to read it some other way |
| `stream.parse_all(text)` | `Result(List(T), json.Error)`, every document in a string |

The stream ends after the first error.

## Example

```test
use std.encoding.json
use std.encoding.json.stream
use std.io
use std.testing

test "one after the other, in whatever pieces they come" {
    from := testing.input("\{\"id\":1\} \{\"id\":2\}\n\{\"id\":3\}", chunk = 4)
    mut all := stream.documents(&from)
    mut sum := 0
    while all.next!() is Some(got) {
        one: (id: int) = got?
        sum += one.id
    }
    sum == 6
}
test "as they are written" {
    from := testing.input("[1, 2]3")
    mut all := stream.documents(&from)
    all.text!() is Some(Ok(first)) and first == "[1, 2]"
    all.text!() is Some(Ok(second)) and second == "3"
    all.text!() is None
}
test "what is wrong ends them" {
    from := testing.input("1\ntwo\n3")
    mut all := stream.documents(&from)
    first: Option(Result(int, stream.Error)) = all.next!()
    first is Some(Ok(1))
    second: Option(Result(int, stream.Error)) = all.next!()
    second is Some(Err(error)) and error.str() == "2:1: expected a number, found two"
    third: Option(Result(int, stream.Error)) = all.next!()
    third is None
}
test "all of a text" {
    stream.parse_all("[1] [2]\n[3]") == Ok([[1], [2], [3]])
}
```
