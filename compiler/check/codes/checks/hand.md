# Written by hand
What `std` has a name for: [checks](../../../../docs/tools/checks/all.md).

## `plain.bytes`
```
f := (all: &List(u8)) -> u16 { bits.or(u16(all[0]), bits.shl(u16(all[1]), 8)) }
main := () { _ = f }
```

## `plain.loop`
```
use std.lists
f := (all: &List(int)) -> bool {
    for one in all { if one > 1 { return True } }
    False
}
main := () { _ = f }
```

## `plain.swap`
```
f := (all: &mut List(int), a: int, b: int) {
    held := all[a]
    all[a] = all[b]
    all[b] = held
}
main := () { _ = f }
```
