# std.encoding.json.stream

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
