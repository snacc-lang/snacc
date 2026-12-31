# Plainer forms
What each of them finds stands in [checks](../../../../docs/tools/checks/all.md).

## `plain.arm`
```
f := (n: int) -> int {
    if n > 1 { return 2 }
    n
}
main := (sys: System) { sys.stdout.print("{f(1)}") }
```

## `plain.assign`
```
f := (n: int) -> int { mut sum := n, sum = sum + n, sum }
```

## `plain.bool`
```
f := (n: int) -> bool { n > 1 => False, True }
```

## `plain.default`
```
f := (n: int, by: int = 2) -> int { n * by }
main := () { _ = f(1, 2), _ = f(1, 3) }
```

## `plain.each`
```
f := (all: &List(int)) -> int {
    mut sum := 0
    for i in 0..all.len() { sum += all[i] }
    sum
}
```

## `plain.extreme`
```
use std.numbers
f := (a: int, b: int) -> int { a < b => a, b }
```

## `plain.fallback`
```
f := (all: &List(int)) -> int { all.get(0) is { Some(it) => it, None => 7 } }
```

## `plain.function`
```
use std.lists
half := (n: &int) -> int { n / 2 }
main := () { _ = [1, 2].map((n) { half(n) }) }
```

## `plain.identity`
```
f := (n: int) -> int { n + 0 }
```

## `plain.last`
```
f := (n: int) -> int {
    m := n + 1
    return m * 2
}
```

## `plain.map`
```
f := (all: &List(int)) -> Option(int) {
    all.get(0) is { Some(it) => Some(it), None => None }
}
```

## `plain.method`
```
Point := (x: int, y: int)
sum := (of: &Point) -> int { of.x + of.y }
main := (sys: System) { sys.stdout.print("{sum(&Point(1, 2))}") }
```

## `plain.name`
```
f := (n: int) -> int {
    m := n * 2
    m
}
```

## `plain.negation`
```
f := (a: int, b: int) -> bool { not (a == b) }
```

## `plain.nested`
```
f := (a: int, b: int) -> int {
    mut n := 0
    if a > 1 { if b > 1 or b < 0 { n = 1 } }
    n
}
```

## `plain.otherwise`
```
f := (a: int) -> int {
    mut n := a
    if a > 1 { return 1 } else { n += 1 }
    n
}
```

## `plain.parens`
```
f := (a: int, b: int) -> int {
    m := (a + b)
    m * m
}
```

## `plain.skip`
```
f := (n: int) -> int {
    mut sum := 0
    for i in 0..n { sum += i, continue }
    sum
}
```

## `plain.text`
```
f := (n: int) -> str { "{n}" }
```

## `plain.try`
```
read := (n: int) -> Result(int, str) { n > 1 => Ok(n), Err("no") }
f := (n: int) -> Result(int, str) {
    m := read(n) is { Ok(it) => it, Err(error) => return Err(error) }
    Ok(m + 1)
}
```

## `plain.twice`
```
low := (all: &List(int)) -> int { mut out := all[0], for one in all { if one < out { out = one } }, out }
least := (all: &List(int)) -> int { mut out := all[0], for one in all { if one < out { out = one } }, out }
main := (sys: System) { sys.stdout.print("{low(&[2, 1])} {least(&[2, 1])}") }
```

## `plain.type`
```
main := (sys: System) {
    name: str = "a"
    sys.stdout.print(name)
}
```
