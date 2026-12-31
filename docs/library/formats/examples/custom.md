# std.encoding.record

A complete format of your own, built as [custom formats](../custom.md) describes: a record written as `name: value` lines, with the same names and attributes as JSON.

```test
use std.encoding.json
use std.encoding.problem
use std.encoding.record
use std.maps
use std.strings

print(T) := (of: &T) -> str {
    mut out := ""
    for v in @T.variants {
        shape: &record.Shape(T) = &@record.Shape.of(v.name)
        mut number := 0
        for f in @v.fields {
            if not record.is_none(&of.@f) or not shape.omits[number] {
                out = "{out}{shape.names[number]}: {shown(&of.@f)}\n"
            }
            number += 1
        }
    }
    out
}
shown(T) := (of: &T) -> str {
    T is str => of.copy()
    T is Integer => of.str()
    T is Option(I) => of is { Some(one) => shown(one), None => "" }
    for v in @T.variants { if v.has(of) { return record.name(v.attr(), v.name) } }
    panic("{T.name} does not stand on a line")
}

parse(T) := (src: str) -> Result(T, problem.Error) {
    read(&src).map_err((fault) { fault.placed(&src) })
}
read(T) := (src: &str) -> Result(T, problem.Fault) {
    for v in @T.variants {
        shape: &record.Shape(T) = &@record.Shape.of(v.name)
        mut found: maps.Map(str, (at: int, text: str)) = maps.Map.new()
        mut at := 0
        for line in src.lines() {
            Some((name, text)) := line.cut(": ") else =>
                return Err(problem.Fault.new(at, problem.Expected("`name: value`", "`{line}`")))
            if found.has(&name) { return Err(problem.Fault.new(at, problem.Duplicate(name))) }
            if not shape.form.skips and not shape.names.has(&name) {
                near := name.nearest(&shape.names)
                return Err(problem.Fault.new(at, problem.Unknown(name, near)))
            }
            found.set!(name, (at = at + line.len() - text.len(), text = text))
            at += line.len() + 1
        }
        return Ok(v.new(for f in @v.fields {
            key := @record.name(f.attr(), f.name)
            found.get(key) is {
                Some(one) => value(&one.text, one.at) is {
                    Ok(it) => it
                    Err(fault) => return Err(fault.in_field(key))
                }
                None => record.default(f.default()) is {
                    Some(it) => it
                    None => return Err(problem.Fault.new(at, problem.Missing(key.copy())))
                }
            }
        }))
    }
    panic("a record has one variant")
}
value(T) := (text: &str, at: int) -> Result(T, problem.Fault) {
    T is str => Ok(text.copy())
    T is Integer => T.parse(text).ok_or(
        problem.Fault.new(at, problem.Expected("an integer", "`{text}`"))
    )
    T is Option(I) => Ok(Some(value(text, at)?))
    tags: &record.Tags(T) = &@record.Tags.new()
    for v in @T.variants {
        if @(v.fields.len() > 0) { @panic("{T.name} does not stand on a line") }
        if text == @record.name(v.attr(), v.name) { return Ok(v.new(for _ in @v.fields { panic("") })) }
    }
    Err(problem.Fault.new(at, problem.Expected("one of {tags.names.join(", ")}", "`{text}`")))
}

State := Open | @json.Key("done") Closed
Task := (id: int, @json.Key("name") title: str, state: State = Open, @json.Omitted due: Option(int))
why := (src: str) -> str {
    got: Result(Task, problem.Error) = parse(src)
    got is { Ok(_) => "it was read", Err(error) => error.str() }
}

test "a type that is marked once" {
    task := Task(3, "tea", Closed, None)
    json.print(&task) == Ok("\{\"id\":3,\"name\":\"tea\",\"state\":\"done\"\}")
    print(&task) == "id: 3\nname: tea\nstate: done\n"
    parse(print(&task)) == Ok(task)
    parse("name: tea\nid: 3") == Ok(Task(3, "tea", Open, None))
}
test "what is wrong and where" {
    why("id: x\nname: tea") == "1:5: id: expected an integer, found `x`"
    why("id: 1\nnames: tea") == "2:1: unknown member names, did you mean name?"
    why("id: 1") == "1:6: missing member name"
    why("id: 1\nname: a\nstate: late") == "3:8: state: expected one of Open, done, found `late`"
}
```
