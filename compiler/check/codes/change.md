# Changing and moving

## `change.name.immutable`
The name is not a `mut`.

```
f := () -> int { n := 1, n = 2, n }
```

## `change.name.captured`
A function changes a name from outside of it.

```
main := () {
    mut n := 1
    go := () { n = 20 }
    go()
    _ = n
}
```

## `change.self.immutable`
A method that takes `&self` changes it.

```
Count := (n: int) { grow := (&self) { self.n += 1 } }
```

## `change.reference.immutable`
Something is changed through a `&`.

```
f := (all: &List(int)) { all[0] = 2 }
```

## `change.reference.target`
A name that holds a `&mut` was to point somewhere else.

```
f := () {
    mut a := 1
    mut r := &mut a
}
```

## `change.value.place`
This cannot be changed or borrowed, since it is not a place.

```
grow := (n: &mut int) { n += 1 }
main := () { grow(&mut (1 + 2)) }
```

## `change.value.temporary`
A value is changed that nobody can see again.

```
Point := (x: int)
main := () { Point(1).x = 2 }
```

## `move.value.used`
The value has moved away.

```
f := () -> int {
    x := [1]
    y := x
    x.len() + y.len()
}
```

## `move.value.borrowed`
A value cannot move out of a part, or from behind a reference.

```
f := (xs: &List(int)) -> List(int) { xs }
```

## `move.loop.used`
A loop moves a value away that the next round needs.

```
f := () -> int {
    all := [1]
    mut n := 0
    for _ in 0..3 { mine := all, n += mine.len() }
    n
}
```

## `move.capture.borrowed`
A function gives away what it captured, and it may be called again.

```
f := () -> int {
    xs := [1]
    go := () -> List(int) { xs }
    go().len()
}
```

## `move.pattern.borrowed`
A value cannot move into the test of a match that may still fail.

```
eat := (t: List(int)) -> int { t.len() }
mk := (n: int) -> Option(List(int)) { Some([n, n]) }
f := (n: int) -> int {
    mk(n) is {
        Some(v) and eat(v) > 5 => 0
        Some(w) => w.len()
        None => 9
    }
}
```

## `copy.function.shape`
An interface asks for a `copy` that takes nothing and is not the copy of a value. That one gives `Self`; give another function another name.

```
Number := interface { copy: (&self) -> int }
```

## `copy.value.unique`
A type with `drop` would be copied, or go into an `any` that can be copied. One whose interface asks for `drop` cannot.

```
f := (sys: &System) -> System { sys.copy() }
```
