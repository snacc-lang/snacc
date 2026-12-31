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
    sys.stdout.print("{n}")
}
```

## `if` chooses an action
```
clamp := (n: int) -> int {
    mut out := n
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

- `0..10` fits the integers from 0 up to 9, and `'a'..='z'` those up to `'z'` itself. Ranges that leave nothing out cover a type, so a `u8` needs no `_` behind `0..128` and `128..=255`.
- `..` behind the parts says that the others do not matter: `Point(y = b, ..)`, `(first, ..)`. Without it a pattern names all of them, so that a new field shows wherever one is taken apart.
- `|` joins patterns that bind the same names. `and` adds a condition.
- After `=>` can also stand a line that has no value: `None => best = 0`, `Some(n) => if n > best { best = n }`. The same holds for every arm.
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

**`for` goes through something, `while` goes on as long as its condition holds.** Without a condition it goes on until something leaves it.

`0..n` ends before `n`, and `0..=n` with it.

`for x in y` goes through a list, a string, a range, or any value with `next: (&mut self) -> Option(T)`. Its left side is like that of `:=`, so `for (a, b) in pairs` takes each item apart. The pattern has to fit every item: a loop skips nothing. `break` ends the innermost loop and `continue` starts its next round. A loop has no value.

A `for` over a call of `split`, `lines`, `words` or `chars` of `std.strings` takes one piece after the other, so no list is made. What it does is the same as with the list: each piece is a `str` of its own, and the body can give the text's name another one.

`@Steps(each)` in front of a method does the same for a method of yours. A `for` directly over a call of it calls the function `each` instead, with what the method is called on and then its arguments. A call anywhere else gives the list. The method takes `&self` and gives a `List(T)`, `each` takes a `&` of the same type and the same arguments and gives what has `next!` with `T`, and what it gives has to be the items of the list, in their order. A type with parameters, or a method with its own, cannot have one.

```
Count := (left: int)
Count {
    pub next! := (&mut self) -> Option(int) {
        self.left == 0 => None
        self.left -= 1
        Some(self.left)
    }
}
Below := (end: int)
Below {
    @Steps(counted)
    pub down := (&self) -> List(int) {
        mut out: List(int) = []
        for one in counted(self) { out.push!(one) }
        out
    }
}
counted := (below: &Below) -> Count { Count(below.end) }

total := (below: &Below) -> int {
    mut sum := 0
    for one in below.down() { sum += one }
    sum
}
```

## Leaving
`return value`, `break` and `continue` can stand wherever a whole value can, because nothing is ever done with it. They are no side of an operator. A line after one of them in the same block is refused. A `while` without a condition and without a `break` never ends either, so it can close a function that returns from inside it.

A function that never comes back gives `Never`, and a call of it can stand wherever a value can too:

```
give_up := (why: str) -> Never { panic("cannot go on: {why}") }
first := (xs: &List(int)) -> int { xs.len() > 0 => xs[0], give_up("it is empty") }
```

Its block has to end in something that does not come back either. There is no value of the type `Never`, so it stands only behind `->`.
