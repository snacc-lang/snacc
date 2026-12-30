# std.uuid

```test
use std.random
use std.testing
use std.uuid

test "made from chance and a clock" {
    chance := testing.entropy(1)
    clock := testing.clock(0)
    one := uuid.v4(&chance)
    one.version() == 4 and one.time() == None
    first := uuid.v7(&chance, &clock)
    _ = clock.sleep(1000)
    first < uuid.v7(&chance, &clock) and first.time() is Some(_)
}
test "text and bytes" {
    Ok(one) := uuid.parse("919108F7-52D1-4320-9BAC-F847DB4148A8") else => panic("it is one")
    one.str() == "919108f7-52d1-4320-9bac-f847db4148a8"
    uuid.from(&one.bytes()) == Some(one)
    uuid.nil < one and one < uuid.max
}
```
