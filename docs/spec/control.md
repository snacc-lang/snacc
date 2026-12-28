# Control

## A block gives its last line
```
area := { side := 4, side * side }
```

A line that defines or changes something has the value `()`. A line whose value is not used is refused unless the value is `()`. Say `_ = f()` to drop it.

## Arms choose a value
**`condition => value`: if the condition holds, the block ends with that value.** Otherwise the next line runs.

```
sign := (n: int) -> int {
    n > 0 => 1
    n < 0 => -1
    0
}
```

This is also the short way to choose: `{ a < b => a, b }`. The last line must give the value for when no arm holds.

In a block that has no value, an arm has nothing to give. It must say where it goes instead, with `return`, `break` or `continue`:

```
print_small := (sys: System, n: int) {
    n > 9 => return
    sys.stdout.print("{n}\n")
}
```

## `if` chooses an action
```
clamp := (n: int) -> int {
    var out := n
    if n < 0 { out = 0 } else if n > 9 { out = 9 }
    out
}
```

An `if` has no value. Values are chosen with arms.

## `is` looks inside a value
`value is pattern` is true when the shape fits. The new names can be used where the test is known to be true: later in the same `and`, after `=>`, and in the body of the `if` or `while`. They do not come out of `not`, `or` or parentheses.

With a block, `is` chooses. Matches are tried from the top and must cover every case.

```
describe := (n: Option(int)) -> str {
    n is {
        Some(0 | 1)       => "tiny"
        Some(x) and x < 0 => "negative"
        Some(_)           => "some"
        None              => "none"
    }
}
```

- `|` joins patterns that bind the same names. `and` adds a condition.
- The value after `=>` can be a change: `None => best = 0`.
- A small name is always new, and a capital name is always an existing variant or type. To compare with an existing value, use `==`.

A definition whose pattern may not fit says what happens then, following the rule for arms:

```
first_or_zero := (xs: &List(int)) -> int {
    Some(x) := xs.get(0) else => 0
    x
}
```

## `for` and `while` repeat
```
count := (n: int) -> int {
    var sum := 0
    for i in 0..n { sum = sum + i }
    while sum > 100 { sum = sum - 100 }
    while True {
        sum % 7 == 0 => break
        sum = sum + 1
    }
    sum
}
```

**`for` goes through something, `while` goes on as long as its condition holds.**

`for x in y` goes through a list, a string, a range, or any value with `next: (&var self) -> Option(T)`. Its left side is like that of `:=`, so `for (a, b) in pairs` takes each item apart. The pattern has to fit every item: a loop skips nothing. `break` ends the innermost loop and `continue` starts its next round. A loop has no value.

## Leaving
`return value`, `break` and `continue` can stand wherever a value can, because nothing is ever done with it. A line after one of them in the same block is refused. `while True` without a `break` never ends either, so it can close a function that returns from inside it. Only the word `True` itself counts, no other condition that happens to hold.

A function that never comes back gives `Never`, and a call of it can stand wherever a value can too:

```
give_up := (why: str) -> Never { panic("cannot go on: {why}") }
first := (xs: &List(int)) -> int { xs.len() > 0 => xs[0], give_up("it is empty") }
```

Its block has to end in something that does not come back either. There is no value of the type `Never`, so it stands only behind `->`.

## `?` passes a failure on
`read(path)?` means exactly

```parts
read(path) is { Ok(v) => v, Err(e) => return Err(e) }
```

and on an `Option`, `Some(v) => v, None => return None`. It works for these two types, in a function that gives the same one.
