# std.encoding.problem

```test
use std.encoding.problem
use std.lists

// A list of bytes behind how many there are.
read := (src: &List(u8)) -> Result(List(u8), problem.Fault) {
    Some(count) := src.get(0) else => Err(problem.Fault.new(0, problem.Expected("a length", "the end")))
    int(count) > src.len() - 1 =>
        Err(problem.Fault.new(0, problem.Expected("{count} bytes", "{src.len() - 1}")))
    Ok(src.slice(1, 1 + int(count)))
}

test "in bytes, and in a text" {
    read(&[2, 7, 8, 9]) == Ok([7, 8])
    read(&[4, 7]) is Err(fault)
        and fault.binary().str() == "byte 0: expected 4 bytes, found 1"
        and fault.in_item(3).in_field("parts").binary().path == "parts[3]"
    placed := problem.Fault.new(3, problem.Missing("id")).in_field("a b").placed("é\nx")
    placed == problem.Error(2, 1, "[\"a b\"]", problem.Missing("id"))
    placed.str() == "2:1: [\"a b\"]: missing member id"
}
```
