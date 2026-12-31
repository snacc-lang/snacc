# std.uuid

UUIDs of [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562). Chance and the time are what the caller hands in.

```parts
use std.uuid

fresh := (sys: &System) -> str { uuid.v7(&sys.random, &sys.clock).str() }
```

| Function | Gives |
|---|---|
| `v4(random: &R)` | a `uuid.Uuid` of chance. `R` is a `random.Source` |
| `v7(random: &R, clock: &C)` | one that begins with the time, so that later ones go behind |
| `parse(text: &str)` | `Result(uuid.Uuid, uuid.Error)`, from 8-4-4-4-12 hex digits |
| `from(bytes: &List(u8))` | `Option(uuid.Uuid)`, from 16 bytes |
| `uuid.nil`, `uuid.max` | all zeros, all ones |

A `Uuid` has `str()` in small letters, `bytes()`, `version()` and `time()`, the nanoseconds since 1970 of a version 7, to the millisecond. They compare as their bytes do.

A version 7 holds the fraction of the millisecond in its next 12 bits (method 3 of section 6.2), so two that are a quarter of a microsecond apart are in order. Those that are closer are in the order of chance, and a clock that goes back takes the order with it.

## Example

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
