# Suspect code
What each of them finds stands in [checks](../../../../docs/tools/checks/all.md).

## `suspect.branch`
```
f := (a: int) -> int { a > 1 => a + 2, a + 2 }
```

## `suspect.covered`
```
f := (a: int) -> int {
    a > 5 => 1
    a > 10 => 2
    0
}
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
A compare that ends at the first difference tells how much was right. `base64.print(key.reveal())` looks the
secret up in a table, which `std.secret.text` does not.
```
use std.secret.Secret
f := (key: &Secret(int), given: int) -> bool { key.reveal() == given }
```

## `suspect.set`
```
f := (n: &mut int) { n = n }
```

## `suspect.shrink`
```
use std.lists
f := (all: &mut List(int)) {
    for i in 0..all.len() {
        if all[i] == 0 { _ = all.remove(i) }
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

## `suspect.unnamed`
A text behind a text, given to a parameter that has a text of its own as its default. Python
writes `print("name:", name)`, and here the second value takes the place of the end of the line.
```
main := (sys: System) {
    name := "ada"
    sys.stdout.print("name:", name)
}
```

## `suspect.swapped`
```
area := (width: int, height: int) -> int { width * height + width }
f := (width: int, height: int) -> int { area(height, width) }
```
