# Suspect code
What each of them finds stands in [checks](../../../../docs/tools/checks/all.md).

## `suspect.always`
```
f := (a: u8) -> bool { a >= 0 }
```

## `suspect.branch`
```
f := (a: int) -> int { a > 1 => a + 2, a + 2 }
```

## `suspect.clamp`
```
use std.numbers
f := (n: int) -> int { numbers.min(numbers.max(n, 10), 5) }
```

## `suspect.contrary`
```
f := (a: int) -> bool { a > 5 and a < 3 }
```

## `suspect.covered`
```
f := (a: int) -> int {
    a > 5 => 1
    a > 10 => 2
    0
}
```

## `suspect.division`
```
f := (a: int, b: int) -> f64 { f64(a / b) }
```

## `suspect.empty`
```
f := (all: &List(int)) -> int {
    mut sum := 0
    for i in all.len()..0 { sum += i }
    sum
}
```

## `suspect.endless`
```
f := (n: int) -> int { f(n - 1) + 1 }
main := (sys: System) { if sys.args().len() > 5 { _ = f(0) } }
```

## `suspect.index`
```
f := (all: &List(int)) -> int { all[all.len()] }
main := () { _ = f }
```

## `suspect.key`
```
use std.maps
main := () { _ = maps.Map.from(&[("a", 1), ("b", 2), ("a", 3)]).get(&"a") }
```

## `suspect.mask`
```
f := (n: int) -> bool { bits.and(n, 4) == 3 }
```

## `suspect.once`
```
f := (all: &List(int)) -> int {
    for one in all { return one }
    0
}
```

## `suspect.path`
```
use std.paths
f := (dir: &str) -> str { paths.join(dir, "/etc") }
```

## `suspect.pointer`
```
use std.c
f := (name: &str) -> bool {
    at := c.Text.from(name).expect("no 0 in it").pointer()
    at.is_null()
}
```

## `suspect.repeat`
```
f := (a: int) -> int {
    a == 1 => 1
    a == 2 => 2
    a == 1 => 3
    4
}
```

## `suspect.same`
```
f := (a: int, b: int) -> bool { a == a and b > 0 }
```

## `suspect.secret`
```
use std.secret.Secret
f := (key: &Secret(int), given: int) -> bool { key.reveal() == given }
```

## `suspect.set`
```
f := (n: &mut int) { n = n }
```

## `suspect.shift`
```
f := (n: u32) -> u32 { bits.shl(n, 32) }
```

## `suspect.shrink`
```
use std.lists
f := (all: &mut List(int)) {
    for i in 0..all.len() {
        if all[i] == 0 { _ = all.remove!(i) }
    }
}
```

## `suspect.swap`
```
f := (a: int, b: int) -> int {
    mut one := a
    mut other := b
    one = other
    other = one
    one - other
}
```

## `suspect.swapped`
```
area := (width: int, height: int) -> int { width * height + width }
f := (width: int, height: int) -> int { area(height, width) }
```

## `suspect.widen`
```
f := (a: u8, b: u8) -> int { int(a * b) }
```

## `suspect.zero`
```
f := (n: int) -> int { n * 0 }
```
