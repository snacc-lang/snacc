# Values

## Definitions
`name: type = value` is the way to define anything: a number, a function, a type. The type can be left out, and then the two signs meet: `name := value`. A definition never changes.

```
limit := 64
double := (n: int) -> int { n * 2 }
Color := Red | Green | Blue
```

In a file, order does not matter. In a block, a name exists from the next line onward. A type that is left out is worked out from how the value is made: `xs := [1, 2]` is a `List(int)`, whatever it is given to later. Only what that leaves open, as `[]` and `None` do, comes from how the name is used. If that is not enough, the compiler asks.

The left side can be a pattern: `(value, panic) := pair`.

## Variables
`:` always brings a new name, and `=` alone gives a value to one that is there. `mut` makes a name that can change. A file has no variables.

```
mut count := 0
count = count + 1
```

The place can be a field or an item: `point.x = 3`, `xs[0] = 9`.

## Integers
`i8 i16 i32 int` have a sign, `u8 u16 u32 u64` do not. The number is how many bits they take, and `int` has 64: `i64` is another name of it. An `int` is what a literal is when nothing else is asked for, and what sizes and positions are.

**A result is exact, or the program panics.** That holds for `+ - * /` and `-n`, and so does dividing by zero. `/` drops the fraction, toward zero. `%` is what is left, with the sign of the left side: `-7 / 2` is `-3`, `-7 % 2` is `-1`.

**Going into a wider type happens by itself**, since nothing is lost: a `u16` goes into a `u32` or an `int`. What it was worked out from is widened first, so no product is lost on the way:

```
area := (w: u16, h: u16) -> u32 { w * h }
```

The two sides of an operator meet in the wider type. `u64` and `int` do not mix, since neither holds every number of the other.

**Going into a narrower type is written:**

| | when it does not fit |
|---|---|
| `u16(n)` | panics |
| `u16.from(n)` | `None` when it does not fit, else `Some` |
| `u16.truncate(n)` | keeps the low bits |

`n += 1` is `n = n + 1`, for each of these operators, for floats and for a type that has the function of one. The place can be a field or an item, and what says which item runs once: `counts[next()] += 1` asks `next` one time.

`+%`, `-%` and `*%` wrap around, for hashes and ciphers. They wrap at the type of their operands, and only the result goes into a wider one. A literal takes the type it is used at, so `x: u8 = 200 +% 100` wraps to 44, and `x: u32 = 200 +% 100` is 300:

```
sum := (a: u8, b: u8) -> u32 { a +% b }

test "it wraps before it is widened" { sum(200, 100) == 44 }
```

`u16.min()` and `u16.max()` are the ends of a type.

`1_000`, `0xFF` and `0b1010` are literals, and `'a'` is the `u8` of that character. A literal is whatever number it stands beside or is wanted as, if it fits. That holds in a list and between the arms of a block or a match, in any order: `[1, n]` is a list of what `n` is.

## Floats
`f32` and `f64` are those of IEEE 754. `1.5`, `1e9` and `2.5e-3` are literals, with a digit on both sides of the point, and an `f64` when nothing else is asked for. `x: f32 = 3` works too, since 3 is one.

**A result is rounded to the nearest float, and nothing panics.** `1.0 / 0` is infinite and `0.0 / 0` is a NaN, which is equal to nothing. All NaNs are one: `x.bits()` gives the same number for each. So a float can be compared with `==` and `<`, but it is not `Eq`: it is no key of a map.

An `f32` goes into an `f64` by itself. An integer that is no literal does not, since `7 / 2` would then be 3 or 3.5 by what it is wanted as.

| | |
|---|---|
| `f64(n)`, `f32(x)` | the nearest float |
| `int(x)` | the same number, and panics when `x` is not whole or does not fit |
| `int(x.floor())` | says how to round: also `ceil`, `trunc`, and `round`, away from 0 in the middle |

`x.str()` has the fewest digits that lead back to the same float: `0.1`, `3.0`, `1e23`. There is no `%`.

`a.total_cmp(&b)` is -1, 0 or 1 in a total order, in which every float has one place: `-inf`, the numbers with `-0.0` before `0.0`, `inf`, and the NaN last. That is what sorting floats needs: `xs.sorted_by((a, b) { a.total_cmp(b) < 0 })`.

## str
`str` is a read-only run of bytes, normally UTF-8. It never changes, so copying one copies no bytes; `t.slice(from, to)` copies what it gives, unless that is all of `t` or nothing, so a small piece never keeps a large string.

`t.len()`, `t[i]` and `t.slice` count bytes, so a slice can cut a character of several: `"héé".slice(0, 2)` is `h` and half of an `é`. What reads text by characters is in `std.strings`: `chars()`, `count_chars()` and `is_utf8()`.

`"line {n}"` puts a value in the string: `{n}` is a block, and its value's `str()` goes there. That is also how strings are joined:

```
greeting := (first: str, last: str) -> str { "hello {first} {last}" }
both := (a: str, b: str) -> str { "{a}{b}" }
```

There is no `+` for strings: `+` is arithmetic, and one way to write it is enough.

Escapes are `\n \r \t \" \' \\ \{ \}` and `\xFF`, in strings and characters alike.

## Lists
`List(T)` holds any number of `T`: `[1, 2, 3]`, `[]`. It grows with `xs.push!(4)`, and `xs.swap!(i, j)` lets two items change places. `xs[i]` counts from 0 and **panics** outside the list; `xs.get(i)` gives an `Option`.

## Tuples
A tuple holds things that belong together. Names are optional, for all fields or none.

```
pair := (3, 4)
point := (x = 3, y = 4)
sum := point.x + point.y
```

Its type looks the same: `(int, int)`, `(x: int, y: int)`. The order is part of the type: `(y: int, x: int)` is another one. The empty tuple `()` means "nothing to say". `(int)` is `int`, as `(1)` is `1`.

When everything in a tuple has an order, the tuple has one: the first part that differs says it, so `(1, "b") < (2, "a")`. That sorts by several things at once: `words.sorted_on((w) { (-w.count, w.text) })`.

## Equality
`==` compares contents, also through references. It works for every type that holds no functions and no `any`. A type parameter says so with a bound: `same(T: Eq)`. `hash.of(&a)` from `std.hash` gives one `int` for such a value, the same for two that are equal. It is no secret and may differ from one version to the next. When the keys of a map crowd one part of its table, the map picks a secret seed for its places, and `hash.of` then gives other numbers. So do not keep a `hash.of` result, or compare it with one from another run. Nothing else shows: a map gives its keys in the order they came.

A type whose fields do not say what it is defines `==` and `hash`. `hash` gives what the type is hashed by. Wherever a value is compared or hashed, also inside another value, these functions are called:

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
1 passed, 0 failed
```

They stand together in one block in the file of the type, since what is equal has the same hash. A type parameter that is not `Eq` there is refused by `==`. Their block asks no more of a type parameter than `Eq` and what the type itself asks, so that they are there for every value that can be compared.
