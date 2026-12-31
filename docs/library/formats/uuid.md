# std.uuid

UUIDs as in [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562): version 4 is random, and version 7 starts with the time, so later ones sort later. You pass in the random source and the clock.

```parts
use std.uuid

fresh := (sys: &System) -> str { uuid.v7(&sys.random, &sys.clock).str() }
```

| Function | Gives |
|---|---|
| `v4(random: &R)` | a random `uuid.Uuid`. `R` is a `random.Source` |
| `v7(random: &R, clock: &C)` | a version 7 one |
| `parse(text: &str)` | `Result(uuid.Uuid, uuid.Error)`, from 8-4-4-4-12 hex digits |
| `from(bytes: &List(u8))` | `Option(uuid.Uuid)`, from 16 bytes |
| `uuid.nil`, `uuid.max` | all zeros, all ones |

A `Uuid` has `str()` in lowercase, `bytes()`, `version()` and `time()`, which is the time of a version 7 in nanoseconds since 1970, to the millisecond. UUIDs compare by their bytes.

## Ordering of version 7

The 12 bits after the time hold the fraction of the millisecond (method 3 of section 6.2), so two made a quarter of a microsecond apart sort in order. Closer ones sort randomly, and if the clock goes back, so does the order.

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
