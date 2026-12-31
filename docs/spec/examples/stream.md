# std.encoding.json.stream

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
