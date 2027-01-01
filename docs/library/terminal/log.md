# std.log

Log what happens, one line per event, with a level and fields.

```parts
use std.log

main := (sys: System) {
    all := log.new(&sys.stderr, &sys.clock)
    all.info("listening", (port = 8080, host = "::"))
    one := all.with((request = 7))
    one.warn("slow")
}
```

This writes `2026-12-30T12:00:00Z info listening port=8080 host=::` and then `2026-12-30T12:00:01Z warn slow request=7`.

| Function | Returns |
|---|---|
| `log.new(&to, &clock, level = log.Info, format = log.Text)` | a `Logger`, which writes lines from `level` on. `log.Json` writes one object per line |
| `debug`, `info`, `warn`, `error(message, fields = ())` | nothing |
| `write(level, message, fields = ())` | the same, for a level known only at run time |
| `with(fields)` | a `Logger` that adds these fields to every line. A field of the line itself wins |
| `has(level)` | `bool`, whether such lines are written, to skip fields that cost much |
| `log.Level.parse(text)` | `Result(Level, mismatch.Error)`: `debug`, `info`, `warn` or `error` |

- `fields` is a record, and its values can be anything with a [JSON](../formats/json.md) form.
- `time`, `level`, `message` and `lost` cannot be field names.
- Text from outside cannot start a new line, add a field or send commands to a terminal.
- A line that cannot be written is no error. The next line that can has `lost`, the number of lines missed.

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
    written := out.str()
    lines := written.lines()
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
