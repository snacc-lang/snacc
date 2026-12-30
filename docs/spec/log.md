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
| `debug`, `info`, `warn` and `error(message, fields = ())` | nothing. `fields` is a record, and its values are anything that has a [JSON](json.md) form |
| `write(level, message, fields = ())` | the same, for a level that is only known when running |
| `with(fields)` | a `Logger` that adds these to each line. A field of the line itself goes before |
| `has(level)` | `bool`, whether such lines are written, for fields that cost much |
| `log.Level.parse(text)` | `Option(Level)`: `debug`, `info`, `warn` or `error` |

`time`, `level`, `message` and `lost` are no names for a field. Text from outside cannot begin a new line, add a field or command a terminal. A line that cannot be written is no error: the next one that can has `lost`, how many there were.
