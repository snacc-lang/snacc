# A format of your own

To write your own encoder or decoder, use `std.encoding.record`, which says how a type wants to be written, and `std.encoding.problem`, which has the errors. JSON, TOML and CSV are built on both, so your format honors the same attributes, such as `@json.Key("user-id")` on a field.

Your format walks over the type with [reflection](../../language/reflection.md). [examples/custom.md](examples/custom.md) is a complete one in about 60 lines.

## std.encoding.record
| | |
|---|---|
| `Key(name)`, `Ignored`, `Omitted` | the attributes, as [JSON](json.md) describes them. A format gives them its own name: `pub Key := record.Key` |
| `Text(what)` | on a type that is one text in every format, see below |
| `record.name(f.attr(), f.name)` | the written name of a field, or of a variant when you pass `v` |
| `tags: &record.Tags(T) = &@record.Tags.new()` | `tags.names` has the written names of all variants |
| `shape: &record.Shape(T) = &@record.Shape.of(v.name)` | how one variant is written |
| `record.is_none(&value.@f)` | whether a field is `None` |
| `record.default(f.default())` | the value for a field that the input lacks: its default, or `None` for an `Option`. Otherwise nothing, and the field is missing |

A `Shape` has two lists with one item per field: `names`, and `omits`, whether to leave the field out when it is `None`. What holds for the whole variant is in `shape.form`:

| | |
|---|---|
| `several` | the type has other variants, so the variant name has to be written |
| `named` | the fields have names |
| `alone` | there is a single field without a name |
| `skips` | unknown members are skipped instead of being an error |

- **Ask at compile time and borrow the result**, as above. Without `@` it is computed again for each value, and without `&` its lists are copied.
- In your format, `@(T.attr() is Some(record.Text(_)))` asks for the mark, `record.parse(&text)` reads such a type and `record.unread(@T.attr(), &text)` is what is wrong when that gives an `Err`.
- Two fields or two variants with the same name are a compile error.
- If `form` decides which code is needed, make it a constant, so the unused code stays out of the program: `form := @{ it: record.Shape(T) = record.Shape.of(v.name), it.form }`.

### A type that is a text
A type marked with `@record.Text("a UUID")` is written as the text that its `str` gives and read with its `parse`, in JSON, TOML and CSV. What stands in the mark is what a reader expects, for its message: ``expected a UUID, found `0190` ``. `uuid.Uuid`, `version.Version` and `ip.Network` have it.

`parse` is `pub`, takes a `&str` and gives a `Result` of the type, with a `str` or a `mismatch.Error` of `std.strings.mismatch` as its error. A number may give an `Option`. A type without the mark is written field by field, whatever methods it has.

```test
use std.encoding.hex
use std.encoding.json
use std.encoding.record
use std.strings

@record.Text("a colour such as #ff8800")
Colour := (parts: List(u8)) {
    pub parse := (text: &str) -> Result(Colour, str) {
        Some(digits) := text.strip_prefix("#") else => return Err("no `#` in front")
        parts := hex.parse(&digits).map_err((why) { why.str() })?
        parts.len() != 3 => Err("not 6 digits")
        Ok(Colour(parts))
    }
    str := (&self) -> str { "#{hex.print(&self.parts)}" }
}

test "in JSON" {
    json.print(&[Colour([0xFF, 0x88, 0])]) == Ok("[\"#ff8800\"]")
    got: Result(List(Colour), json.Error) = json.parse("[\"#ff8800\", \"red\"]")
    got is Err(why)
        and why.str() == "1:13: [1]: expected a colour such as #ff8800, found `red`"
}
test "in a format of your own" {
    red: Result(Colour, str) = record.parse("red")
    red == Err("no `#` in front")
    record.unread(Some(record.Text("a colour")), "red").str() == "expected a colour, found `red`"
}
```

## std.encoding.problem
| | |
|---|---|
| `Problem` | what is wrong, each with a message: `Expected(what, found)`, `Missing(name)`, `Unknown(name, near)`, `Duplicate(name)`, `OutOfRange(number, type)`, `TooDeep(most)` and so on |
| `Fault.new(at, problem)` | a problem at a byte offset. It is one machine word, cheap to pass up through your parser |
| `fault.in_field(name)`, `in_item(number)` | the same fault with one more step on its path |
| `fault.placed(&src)` | the `Error` for a text input, with `line`, `column`, `path` and `problem`: `3:14: [0].title: expected a string, found a number` |
| `fault.binary()` | the `BinaryError` for bytes, with `at`, `path` and `problem`: `byte 7: [0].title: expected a text, found bytes` |

When you decode bytes, `str.from_slice(&bytes, from, to)` makes a string from a part of them and `text.is_utf8()` checks it. Check a length from the input against the bytes you have before you reserve room for it.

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
