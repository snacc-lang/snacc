# A format of your own

`std.encoding.record` says how a type wants to be written, and `std.encoding.problem` has the errors. JSON, TOML and CSV are built with both, so a format of a package honours the same marks: `@json.Key("user-id")` in front of a field counts there too. The format goes through the type itself, with [reflection](../../language/reflection.md). A whole one in 60 lines: [examples/record.md](examples/custom.md).

## std.encoding.record
| | |
|---|---|
| `Key(name)`, `Ignored`, `Omitted` | the marks, as [json](json.md) describes them. A format gives them a second name: `pub Key := record.Key` |
| `record.name(f.attr(), f.name)` | the name in a text of a field, or of a variant with `v` |
| `tags: &record.Tags(T) = &@record.Tags.new()` | in `tags.names` those of all variants |
| `shape: &record.Shape(T) = &@record.Shape.of(v.name)` | how one variant is written |
| `record.is_none(&value.@f)` | whether a field is a `None` |
| `record.default(f.default())` | what a field gets that is not there: its default, `None` for an `Option`, or nothing, and then it is missing |

A `Shape` has `names` and `omits`, a list each with one item for every field: its name, and whether it is left out when it is `None`. What is the same for all of them is in `shape.form`:

| | |
|---|---|
| `several` | the type has other variants, so the name has to be written |
| `named` | the fields have names |
| `alone` | it is one field without a name |
| `skips` | unknown members are left out and no error |

- **Ask while compiling and borrow it**, as above. Without the `@` each value works it out again, and without the `&` its lists are copied.
- Two fields or two variants with one name are refused while compiling.
- Where the `form` decides which code there is, make it a constant, and the rest is not in the program: `form := @{ it: record.Shape(T) = record.Shape.of(v.name), it.form }`.

## std.encoding.problem
| | |
|---|---|
| `Problem` | what is wrong: `Expected(what, found)`, `Missing(name)`, `Unknown(name, near)`, `Duplicate(name)`, `OutOfRange(number, type)`, `TooDeep(max)` and so on, each with its text |
| `Fault.new(at, problem)` | a problem at a byte. It is one word, for the functions of a reader to pass on |
| `fault.in_field(name)`, `in_item(number)` | the same, seen from one step further out |
| `fault.placed(&src)` | the `Error` of a text, with `line`, `column`, `path` and `problem`: `3:14: [0].title: expected a string, found a number` |
| `fault.binary()` | the `BinaryError` of bytes, with `at`, `path` and `problem`: `byte 7: [0].title: expected a text, found bytes` |

`str.from_slice(&bytes, from, to)` makes a string of a part of the bytes, and `text.is_utf8()` says whether it is one. What a length in the input claims is held against the bytes that are there, before room is made for it.

## std.encoding.problem in use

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
