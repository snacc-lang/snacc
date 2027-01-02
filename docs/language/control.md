# Control flow

How to choose between values and actions, take a value apart, and repeat.

```
sign := (n: int) -> int {
    n > 0 => 1
    n < 0 => -1
    0
}
```

## A block gives its last line
```
area := { side := 4, side * side }
```

A line that defines or changes something has the value `()`. An unused value other than `()` is refused. Write `_ = f()` to drop it.

## Arms choose a value
**`condition => value`: if the condition holds, the block ends with that value.** Otherwise the next line runs. In `sign` above, the last line gives the value for when no arm holds, and there has to be one.

This is also the short way to choose between two: `{ a < b => a, b }`.

In a block that has no value, an arm has nothing to give. It has to say where it goes, with `return`, `break` or `continue`:

```
print_small := (sys: System, n: int) {
    n > 9 => return
    sys.stdout.print("{n}")
}
```

## `if` chooses an action
An `if` has no value. To choose a value, use arms.

```
clamp := (n: int) -> int {
    mut out := n
    if n < 0 { out = 0 } else if n > 9 { out = 9 }
    out
}
```

## `is` matches a pattern
`value is pattern` is true when the value has that shape. With a block, `is` chooses: the arms are tried from the top and must cover every case.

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

In a pattern:

- A small name is always new, and a capital name is always an existing variant or type. To compare with an existing value, use `==`.
- `0..10` matches the integers from 0 to 9, and `'a'..='z'` includes `'z'`. Ranges without gaps cover a type, so a `u8` needs no `_` after `0..128` and `128..=255`.
- `..` after the parts says that the others don't matter: `Point(y = b, ..)`, `(first, ..)`. Without it a pattern names all of them, so a new field shows up wherever the type is taken apart.
- Parts without `=` go by their place. So `Size(height, width)` is refused for a `Size := (width: int, height: int)`: write `Size(height = height, width = width)`, or the order of the type.
- `|` joins patterns that bind the same names.
- A condition behind `|` in an arm is asked for each way that fits, from the left, until it holds: `(1, 9)` fits `(n, _) | (_, n) and n > 5` with `n` as 9. In an `if` or a `while` only the first way that fits counts.
- A way that the ones before it cover is refused, as `1 | 1`, or `(n, _) | (_, n)` without a condition.
- `and` adds a condition, and one with `or` takes parentheses: `Some(n) and (n < 0 or n > 9)`.

After `=>` can also come a line that has no value: `None => best = 0`, `Some(n) => if n > best { best = n }`. This holds for every arm.

New names can be used where the match is known to have held: later in the same `and`, after `=>`, and in the body of the `if` or `while`. They don't get out of `not`, `or` or parentheses.

### Patterns in definitions
If a pattern in a definition may not match, an `else` arm says what happens then:

```
first_or_zero := (xs: &List(int)) -> int {
    Some(x) := xs.get(0) else => 0
    x
}
```

## `for` and `while` repeat
```
count := (n: int) -> int {
    mut sum := 0
    for i in 0..n { sum = sum + i }
    while sum > 100 { sum = sum - 100 }
    while {
        sum % 7 == 0 => break
        sum = sum + 1
    }
    sum
}
```

- `for` goes through a list, a string, a range, or any value with `next: (&mut self) -> Option(T)`.
- `while` runs as long as its condition holds. Without a condition it runs until something leaves it.
- `0..n` stops before `n`, and `0..=n` includes it. Both are [values](values.md#ranges) too.
- The left side of `for` works like that of `:=`, so `for (a, b) in pairs` takes each item apart. The pattern must fit every item.
- `break` ends the innermost loop and `continue` starts its next round. A loop has no value.

A `for` over a call of `split`, `lines`, `words` or `chars` from `std.strings` takes one piece after the other without making a list. It behaves like a loop over the list: each piece is a [view](views.md) of the text, so the body can't assign a new text to the name you split. To change it in the loop, go through a copy: `for word in line.copy().split(" ")`.

A loop over a type of your own: [iterators](iterators.md).

## Leaving early
`return value`, `break` and `continue` can stand wherever a whole value can, but not as a side of an operator. A line after one of them in the same block is refused. A `while` without a condition and without a `break` never ends, so it can be the last thing in a function that returns from inside it.

A function that never returns has the result type `Never`, and a call of it can stand wherever a value is needed:

```
give_up := (why: str) -> Never { panic("cannot go on: {why}") }
first := (xs: &List(int)) -> int { xs.len() > 0 => xs[0], give_up("it is empty") }
```

Its block has to end in something that doesn't return either. `Never` has no values, so it only appears after `->`.
