# How values are written

## `grammar.token.expected`
Something else has to come here.

```
size := 1 as int
```

## `grammar.token.unexpected`
This cannot come here.

```
all := [1, , 2]
```

## `grammar.line.dot`
A line starts with a dot, which goes on with the line before.

```
Color := Red | Green
f := () -> List(Color) {
    if True { return [] }
    .new()
}
main := () { _ = f() }
```

## `grammar.depth.limit`
More than 256 levels stand inside each other.

## `grammar.value.missing`
A value is missing.

```
size := 2 +
```

## `grammar.value.blank`
`_` is read, and it only throws away.

```
f := () -> int { _ }
```

## `grammar.return.outside`
`return` stands outside of a function.

```
a := return 1
```

## `grammar.condition.match`
A `{ }` behind `is` holds the arms of a match, so no block follows the condition.

```
f := (n: int) {
    if n is {
        0 => return
        _ => ()
    }
}
```

## `grammar.condition.missing`
A condition is missing.

```
f := (n: int) -> int {
    if { n > 3 } { return 1 }
    2
}
```

## `grammar.match.chain`
What an `is` gives is used further without parentheses.

```
f := (a: Option(int)) -> int { a is { Some(n) => n, None => 0 } + 1 }
```

## `grammar.loop.range`
A loop does not say what it goes over.

```
main := () {
    for { return }
}
```

## `grammar.loop.condition`
A loop needs a condition, or has one that says nothing.

```
main := () {
    while True { return }
}
```

## `grammar.loop.pattern`
A loop has several patterns where one stands.

```
main := () {
    for i, x in [1, 2] { _ = i + x }
}
```

## `grammar.string.constant`
A string that has to be known has `{ }` in it.

```
f := () -> str { use "{1}.txt" }
```

## `grammar.string.format`
A `{ }` has a format behind its value.

```
f := (n: int) -> str { "{n:>8}" }
```

## `operator.mixed.logic`
`and` and `or` are mixed.

```
f := (a: bool, b: bool, c: bool) -> bool { a and b or c }
```

## `operator.mixed.remainder`
`%` is mixed with `*`, `/` or `%`.

```
f := (a: int) -> int { a * 2 % 3 }
```

## `operator.chained.comparison`
Two comparisons follow each other.

```
f := (a: int) -> bool { 1 < a < 3 }
```

## `tuple.field.names`
Only some parts of a tuple have a name.

```
main := () { _ = (1, b = 2) }
```

## `tuple.field.twice`
A part is given twice.

```
Pair := (x: int, x: int)
```
