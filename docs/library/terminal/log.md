# std.log

A line for each thing that happened, with a level and fields:

```parts
use std.log

main := (sys: System) {
    all := log.new(&sys.stderr, &sys.clock)
    all.info("listening", (port = 8080, host = "::"))
    one := all.with((request = 7))
    one.warn("slow")
}
```

That is `2026-12-30T12:00:00Z info listening port=8080 host=::` and then `2026-12-30T12:00:01Z warn slow request=7`.

| Function | Gives |
|---|---|
| `log.new(&to, &clock, level = log.Info, format = log.Text)` | a `Logger`, which writes the lines from `level` on. `log.Json` writes an object on each line |
| `debug`, `info`, `warn` and `error(message, fields = ())` | nothing. `fields` is a record, and its values are anything that has a [JSON](../formats/json.md) form |
| `write(level, message, fields = ())` | the same, for a level that is only known when running |
| `with(fields)` | a `Logger` that adds these to each line. A field of the line itself goes before |
| `has(level)` | `bool`, whether such lines are written, for fields that cost much |
| `log.Level.parse(text)` | `Option(Level)`: `debug`, `info`, `warn` or `error` |

`time`, `level`, `message` and `lost` are no names for a field. Text from outside cannot begin a new line, add a field or command a terminal. A line that cannot be written is no error: the next one that can has `lost`, how many there were.

## Example

```test
use std.log
use std.strings
use std.testing

test "a level, a message and fields" {
    out := testing.output()
    clock := testing.clock(0)
    all := log.new(&out, &clock)
    all.info("listening", (port = 8080, host = "a b"))
    all.debug("not written")
    out.str() == "1970-01-01T00:00:00Z info listening port=8080 host=\"a b\"\n"
}
test "fields for every line of a request" {
    out := testing.output()
    clock := testing.clock(0)
    all := log.new(&out, &clock, level = log.Debug)
    one := all.with((request = 7))
    one.debug("start")
    one.warn("slow", (ms = 900))
    one.error("failed")
    lines := out.str().lines()
    lines[1] == "1970-01-01T00:00:00Z warn slow request=7 ms=900"
    lines.len() == 3
}
test "a level by its name" {
    out := testing.output()
    clock := testing.clock(0)
    level := log.Level.parse("warn").or(log.Info)
    all := log.new(&out, &clock, level = level, format = log.Json)
    all.write(level, "full")
    out.str() == "\{\"time\":\"1970-01-01T00:00:00Z\",\"level\":\"warn\",\"message\":\"full\"\}\n"
    level.str() == "warn" and all.has(log.Error) and not all.has(log.Info)
}
```
