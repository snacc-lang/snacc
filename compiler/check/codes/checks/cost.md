# Costs
What each of them finds stands in [checks](../../../../docs/tools/checks/all.md).

## `cost.copy`
```
f := (n: int) -> int { m := n + 1, m.copy() }
```

## `cost.filter`
```
use std.lists
f := (all: &List(int)) -> int { all.filter((n) { n > 1 }).len() }
```

## `cost.join`
```
f := (all: &List(str)) -> str {
    mut out := ""
    for one in all { out = "{one}{out}" }
    out
}
```

## `cost.last`
```
f := (n: int) -> List(str) {
    name := "{n}"
    mut all: List(str) = []
    all.push!(name.copy())
    all
}
```

## `cost.search`
```
f := (all: &List(int), some: List(int)) -> int {
    mut count := 0
    for one in all { if some.has(one) { count += 1 } }
    count
}
```

## `cost.shift`
```
use std.lists
f := (all: List(int)) -> int {
    mut left := all.copy()
    mut sum := 0
    while left.len() > 0 { sum += left.remove!(0) }
    sum
}
```

## `cost.sort`
```
use std.sort
f := (all: &List(int)) -> int { all.sorted().get(0) is { Some(it) => it, None => 0 } }
```

## `cost.text`
```
f := (n: int) -> str { "at {n.str()}" }
```

## `cost.twice`
```
use std.maps
f := (ages: &maps.Map(str, int), name: &str) -> int {
    { ages.has(name) => ages.get(name).or(0) + 1, 0 }
}
```
