# std.log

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
    out.str() == "\{\"time\": \"1970-01-01T00:00:00Z\", \"level\": \"warn\", \"message\": \"full\"\}\n"
    level.str() == "warn" and all.has(log.Error) and not all.has(log.Info)
}
```
