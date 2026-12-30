# std.version

```test
use std.version

test "versions and their order" {
    Ok(old) := version.parse("1.2.0-rc.1+linux") else => panic("it is one")
    Ok(new) := version.parse("1.2.0") else => panic("it is one")
    old < new and old.str() == "1.2.0-rc.1+linux" and (old.minor, old.pre) == (2, "rc.1")
}
test "requirements" {
    Ok(wanted) := version.Requirement.parse(">=1.2, <2") else => panic("it is one")
    Ok(found) := version.parse("1.4.0") else => panic("it is one")
    wanted.matches(&found) and wanted.str() == ">=1.2, <2"
}
test "what is wrong" {
    version.parse("v1") is Err(error) and error.str() == "at 0: expected a number, found `v`"
}
```
