# Values

How to define values and variables, and the built-in ones: numbers, strings, lists and tuples. [Records and variants](types.md) have their own page.

```
limit := 64
double := (n: int) -> int { n * 2 }
Color := Red | Green | Blue
```

## Definitions
`name: type = value` defines anything: a number, a function, a type. You can leave the type out, and then the two signs meet: `name := value`. A definition never changes. The left side can be a pattern: `(value, panic) := pair`.

In a file, order doesn't matter. In a block, a name exists from the next line on.

A type that you leave out comes from how the value is made: `xs := [1, 2]` is a `List(int)`, whatever it's passed to later. What that leaves open, as `[]` and `None` do, comes from how the name is used. If that isn't enough, the compiler asks for the type.

## Variables
`:` always brings a new name, and `=` alone assigns to one that exists. `mut` makes a name that can change. A file has no variables.

```
mut count := 0
count = count + 1
```

You can also assign to a field or an item: `point.x = 3`, `xs[0] = 9`.

`n += 1` is `n = n + 1`. This works for each arithmetic operator, on integers, floats and any type that [defines the operator](machine.md#operators-are-functions). The target is evaluated once: `counts[next()] += 1` calls `next` one time. It is also read first, so in `n += f(&mut n)` the sum starts from what `n` was before `f` ran.

## Integers
`i8 i16 i32 int` are signed, `u8 u16 u32 u64` are unsigned. The number is the size in bits. `int` has 64, and `i64` is another name for it. A literal is an `int` when nothing else is asked for, and sizes and positions are `int` too.

**A result is exact, or the program panics.** This holds for `+ - * /` and `-n`, and dividing by zero panics too. `/` drops the fraction, toward zero. `%` is the remainder, with the sign of the left side: `-7 / 2` is `-3`, `-7 % 2` is `-1`.

`1_000`, `0xFF` and `0b1010` are literals, and `'a'` is the `u8` of that character. A literal takes the type of the number next to it, or the type that's expected, if it fits. That also works in a list and between the arms of a block or a match, in any order: `[1, n]` is a list of the type of `n`. What is worked out from literals alone is a literal too: in `x: f64 = 7 / 2` both are floats, and `x` is 3.5.

`u16.min()` and `u16.max()` are the limits of a type.

### Converting
A value goes into a wider type by itself, since nothing is lost: a `u16` goes into a `u32` or an `int`. The operands are widened before the operation, so a product isn't cut off:

```
area := (w: u16, h: u16) -> u32 { w * h }
```

The two sides of an operator meet in the wider type. `u64` and `int` don't mix, since neither holds every number of the other.

Going into a narrower type is written out:

| Written | If `n` doesn't fit |
|---|---|
| `u16(n)` | panics |
| `u16.from(n)` | `None`, and otherwise `Some` |
| `u16.truncate(n)` | keeps the low bits |

### Wrapping
`+%`, `-%` and `*%` wrap around, for hashes and ciphers. They wrap at the type of their operands, and only the result is widened. A literal beside an operand has to fit its type: `n +% 300` is refused for a `u8`. Literals alone take the type they're used at, so `x: u8 = 200 +% 100` wraps to 44, and `x: u32 = 200 +% 100` is 300:

```
sum := (a: u8, b: u8) -> u32 { a +% b }

test "it wraps before it is widened" { sum(200, 100) == 44 }
```

## Floats
`f32` and `f64` are IEEE 754 floats. `1.5`, `1e9` and `2.5e-3` are literals, with a digit on both sides of the point. They are `f64` when nothing else is asked for. `x: f32 = 3` works too.

**A result is rounded to the nearest float, and nothing panics.** `1.0 / 0` is infinite and `0.0 / 0` is a NaN, which is equal to nothing. All NaNs count as one: `x.bits()` gives the same number for each. You can compare floats with `==` and `<`, but a float isn't `Eq`, so it can't be a map key. There is no `%` and no wrapping, so `x: f64 = 7 % 2` is refused too.

An `f32` goes into an `f64` by itself. An integer that isn't a literal doesn't, since `a / b` of two integers would then be 3 or 3.5 depending on the expected type.

| Written | Gives |
|---|---|
| `f64(n)`, `f32(x)` | the nearest float |
| `int(x)` | the same number, and panics when `x` is not whole or doesn't fit |
| `int(x.floor())` | says how to round: also `ceil`, `trunc`, and `round`, which goes away from 0 in the middle |

`x.str()` gives the fewest digits that read back as the same float: `0.1`, `3.0`, `1e23`.

To sort floats use `a.total_cmp(&b)`: `xs.sorted_by((a, b) { a.total_cmp(b) < 0 })`. It returns -1, 0 or 1 in a total order: `-inf`, the numbers with `-0.0` before `0.0`, `inf`, and NaN last.

## Strings
`str` is a read-only sequence of bytes, normally UTF-8. It never changes, so copying one copies no bytes. `t.slice(from, to)` copies the bytes it returns, so a small piece never keeps a large string in memory, and `t.view(from, to)` only [points to them](views.md).

`t.len()`, `t[i]` and `t.slice` count bytes, so a slice can cut a multi-byte character in two: `"héé".slice(0, 2)` is `h` and half of an `é`. To work with characters use `chars()`, `count_chars()` and `is_utf8()` from `std.strings`.

`{n}` in a string is a block, and the string gets the [`str()`](../library/core.md#every-value-as-a-string) of its value. This is also how you join strings, since `+` is only for numbers:

```
greeting := (first: str, last: str) -> str { "hello {first} {last}" }
both := (a: str, b: str) -> str { "{a}{b}" }
```

Strings and characters have the same escapes: `\n \r \t \" \' \\ \{ \}` and `\xFF`. Any other character stands for itself, such as `é`.

A string ends on its line. Join the lines of a longer text, `["one", "two"].join("\n")` with `use std.strings`, or [embed a file](modules.md#embedding-files).

## Lists
`List(T)` holds any number of `T`: `[1, 2, 3]`, `[]`. `xs.push(4)` adds one and `xs.swap(i, j)` swaps two items. `xs[i]` counts from 0 and **panics** outside the list, while `xs.get(i)` gives an `Option`. [core](../library/core.md) has the other functions.

## Tuples
A tuple groups values. Either all fields have names or none does.

```
pair := (3, 4)
point := (x = 3, y = 4)
sum := point.x + point.y
```

The type looks the same: `(int, int)`, `(x: int, y: int)`. Order is part of the type, so `(y: int, x: int)` is a different one. The empty tuple `()` means there is nothing to say. `(int)` is `int`, as `(1)` is `1`.

Tuples compare field by field when every field has an order: the first field that differs decides, so `(1, "b") < (2, "a")`. To sort by several things: `words.sorted_on((w) { (-w.count, w.text) })`.

## Ranges
`a..b` is the integers from `a` up to, not including, `b`, and `a..=b` includes `b`. It is a value of the type `Range`: you can keep it, pass it, compare it and loop over it, and it is copied like a number.

```test
test "ranges as values" {
    kept := 2..6
    kept.len() == 4 and kept.has(2) and not kept.has(6)
    (6..2).len() == 0
    down := (0..10).rev().step_by(3)
    mut seen := ""
    for i in down { seen = "{seen}{i} " }
    seen == "9 6 3 0 "
    "{kept}" == "2..6"
}
```

The fields are `start`, `end`, `step` and `closed`. `rev()` gives the same numbers backwards, `step_by(n)` every `n`th of them. Both ends are `int`. Two ranges are equal when their fields are, so `0..3` and `0..=2` are not. `map`, `filter`, `sum` and the like are in [std.ranges](../library/collections/ranges.md). A range is no index: a part of a list is `xs.slice(from, to)`.

## Equality
`==` compares contents, also through references. It works for every type that holds no functions and no `any`. A type parameter needs the bound `Eq` for it: `same(T: Eq)`.

`hash.of(&a)` from `std.hash` gives an `int` for such a value, the same for two equal ones.

**Don't store a `hash.of` result or compare it with one from another run.** It's no secret, it may differ between versions, and a map with many keys crowded in one part of its table picks a secret seed, after which `hash.of` gives other numbers. Nothing else shows this: a map lists its keys in the order they were added, where [a removed one gives its place to the last](../library/collections/maps.md).

### Types with their own equality
When the fields of a type don't say what it is, define `==` and `hash`. `hash` returns the value to hash instead of the type itself. Both are called wherever a value is compared or hashed, also inside another value:

```
use std.sort
Bag := (items: List(int)) {
    == := (&self, other: &Self) -> bool { self.items.sorted() == other.items.sorted() }
    hash := (&self) -> List(int) { self.items.sorted() }
}
test "the order means nothing" { Some(Bag([1, 2])) == Some(Bag([2, 1])) }
main := () { }
```
```tests
✓ 1 passed
```

- The two stand together in one block in the file of the type, since equal values must have the same hash.
- Both sides are of one type. So a `Bag(&int)` can't be compared with a `Bag(int)`, while a `List(&int)` can with a `List(int)`.
- A type parameter that isn't `Eq` there can't be compared with `==`.
- That block can't ask more of a type parameter than `Eq` and what the type itself asks, so the functions exist for every value that can be compared.
