# Patterns and matches

## `pattern.field.count`
The number of parts is wrong.

```
f := (o: Option(int)) -> bool { o is Some }
```

## `pattern.field.order`
A name in a pattern is that of another field.

```
Size := (width: int, height: int)
f := (s: Size) -> int {
    Size(height, width) := s
    width - height
}
```

## `pattern.range.empty`
The range ends before it begins.

```
f := (n: int) -> bool { n is 9..5 }
```

## `pattern.choice.names`
Patterns joined with `|` bind different names.

```
Shape := Square(int) | Circle(int)
f := (s: Shape) -> int {
    s is { Square(side) | Circle(radius) => 1 }
}
```

## `pattern.choice.covered`
What stands before it fits all that this side of a `|` fits, so it is never reached.

```
f := (n: int) -> bool { n is 0..10 | 5 }
```

## `pattern.else.missing`
The pattern may not fit and there is no `else`.

```
f := (first: Option(int)) -> int {
    Some(n) := first
    n
}
```

## `pattern.else.unreachable`
The pattern always fits, so its `else` never runs.

```
f := (p: (int, int)) -> int {
    (a, b) := p else => 0
    a + b
}
```

## `match.arm.missing`
A case is not covered.

```
Color := Red | Green | Blue
f := (c: Color) -> int { c is { Red => 1, Green => 2 } }
```

## `match.arm.unreachable`
An arm can never be reached.

```
f := (n: int) -> int {
    n is {
        _ => 1
        0 => 2
    }
}
```

## `match.arm.limit`
Whether the arms cover everything takes too long to find out.
