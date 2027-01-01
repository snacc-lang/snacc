# Suspect numbers
What each of them finds stands in [checks](../../../../../docs/tools/checks/all.md).

## `suspect.always`
```
f := (a: u8) -> bool { a >= 0 }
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

## `suspect.division`
```
f := (a: int, b: int) -> f64 { f64(a / b) }
```

## `suspect.mask`
```
f := (n: int) -> bool { bits.and(n, 4) == 3 }
```

## `suspect.shift`
```
f := (n: u32) -> u32 { bits.shl(n, 32) }
```

## `suspect.widen`
```
f := (a: u8, b: u8) -> int { int(a * b) }
```

## `suspect.zero`
```
f := (n: int) -> int { n * 0 }
```
