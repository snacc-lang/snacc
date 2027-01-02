# Core

These names come from `core`, and every file sees them without `use`. For anything else you write `use`.

## Types and functions

| Name | Meaning |
|---|---|
| `int`, `i8` to `i32`, `u8` to `u64`, `str`, `List(T)`, `Array(T, n)` | see [values](../language/values.md) |
| `bool := True \| False` | the value of a condition |
| `Option(T) := Some(T) \| None` | something that may be missing |
| `Result(T = (), E = any Error) := Ok(T) \| Err(E)` | something that may fail, and why: [errors](../language/errors.md) |
| `Rc(T)` | a value with several owners |
| `Range` | what `a..b` and `a..=b` are: [ranges](../language/values.md#ranges) |
| `System` | what `main` is given |
| `Shown`, `Keyed(K)`, `Next(T)`, `Dropped` | interfaces that [the language calls](../language/interfaces.md#what-the-language-calls) |
| `Ord` | interface: `<: (&self, &Self) -> bool` |
| `Eq` | interface without functions: every type that `==` can compare fits it, but floats and what holds one |
| `Enum` | interface without functions: every type of variants fits it |
| `Integer` | interface without functions: every type of [integers](../language/values.md#integers) fits it, and what is bound by it counts and compares like one |
| `Float` | the same for `f32` and `f64` |
| `Number` | the same for every integer and every float |
| `Error` | interface: `str: (&self) -> str` |
| `Never` | the result type of a function that never returns |
| `exit(code: u8) -> Never` | ends the program with this code |
| `panic(message: str) -> Never` | ends it with code 101 and a message, for what should not happen |
| `replace(place: &mut T, new: T) -> T` | puts `new` in the place and returns the old value, so you can take a field out of something you only borrow |

## Methods on built-in types

| On | Functions |
|---|---|
| every type | `x.str()`, see [below](#every-value-as-a-string), and `x.copy()`, unless it has a [`drop`](../language/types.md#owning-something) |
| `Rc(T)` | `s.value()`, a `&T`, and `s.replace(other) -> Option(T)` |
| every integer | `n.str()`, and on the type `u16.parse(&t) -> Option(u16)`, `u16.from(n) -> Option(u16)`, `u16.truncate(n)`, `u16.min()`, `u16.max()` |
| `f32`, `f64` | `x.str()`, `x.fixed(2)` with so many digits behind the point, `x.abs()`, `x.sqrt()`, `x.floor()`, `x.ceil()`, `x.trunc()`, `x.round()`, `x.is_nan()`, `x.is_finite()`, `x.total_cmp(&y)` for a [total order](../language/values.md#floats), `x.bits()`, and on the type `f64.parse(&t) -> Option(f64)`, which reads anything `str` writes, `inf` and `nan` included, `f64.from_bits(n)`, `f64.max()`, `f64.inf()`, `f64.nan()` |
| `bool` | `b.str()` |
| `Option(T)`, `Result(T, E)` | [`or`, `map`, `map_err`, `context`, `ok`, `ok_or`, `expect`](../language/errors.md#handling-one) |
| `str` | `t.str()`, `t.len()` in bytes, `t.get(i) -> Option(u8)`, `t[i]`, `t.slice(from, to)`, `t.bytes() -> List(u8)`, `t < u` byte by byte, `t.control_len(i)` (the length in bytes of the character at `i` if it is a control that a terminal obeys or one that changes text direction, else 0), and on the type `str.from(&bytes)` and `str.from_slice(&bytes, from, to)`, which takes a part of them |
| `List(u8)` | `xs.push_str(&t)` adds the bytes of a string, `xs.push_slice(&t, from, to)` those from `from` up to `to`, and `xs.push_int(n)` the digits of an integer, without making one |
| `Array(T, n)` | `n` items stored inline in the value: `key: Array(u8, 32) = Array.repeat(0)`, `Array.from(&list, at)`, and a literal `[1, 2, 3]` where an array is expected. `a.len()`, `a.get(i)`, `a[i]`, `a.swap(one, other)`, `a.list()`. It takes at most 1 MiB |
| `Simd(T, n)` | `n` numbers processed together, where `n` is a power of two: see [lanes](../language/lanes.md) |
| `List(T)` | `List.repeat(0, 9)`, each item a copy of the first, `xs.len()`, `xs.get(i)`, `xs[i]`, `xs.push(item)`, `xs.pop() -> Option(T)`, `xs.truncate(len)`, which empties the list for a negative `len`, `xs.swap(one, other)`, `xs.pushed(item) -> List(T)`, which takes the list and gives it back one longer |

## Every value as a string
Every value has `str` and can go inside a string: `"{config}"`. That only borrows it. A type chooses how it looks with a `str` of its own. Without one, it prints as you would write it in a program, with all of its fields:

```
Task := (id: int, title: str, tags: List(str))
line := (task: &Task) -> str { "{task}" }  // Task(id = 1, title = "tea", tags = ["home"])
```

A string on its own has no quotes, and one inside something else does. A long value goes over several lines with [`layout.pretty(&value)`](terminal/layout.md#values). Because every value has `str`, every value fits `Error` and can be the error of a `Result`. Bytes are a list of numbers and print as one: `str.from(&bytes)` turns them into a string.

## When a program panics
It prints why, then where, to standard error:

```grammar
panic: index 7 out of bounds: length 3 [index.item.bounds]
  main.sn:12:9 in total
  main.sn:30:5 in main
```

The first place is the operation that panicked, followed by each call that led there, up to `main`. Inlined calls are listed too. A line that repeats, as in a recursion, is shown once with how often: `(30 times)`. Places inside `core` are left out, so the first one is where you called into it. With more than fifteen places you see the first ten, the last five, and how many are in between.

## Lists and strings

- `xs.get(i)` is an `Option(&T)`, which is [read](../language/references.md#references) as an `Option(T)` when `T` is copied freely.
- `xs.has(&item)` says whether an equal item is in the list, for items that are `Eq`.
- `xs.reserve(more)` makes room for that many more items.
- A list keeps its room when items go. `xs = xs.copy()` keeps about what its items need, and `xs = []` frees all of it.
- `xs.extend(&other)` adds a copy of every item of `other`. `xs.extend_slice(&other, from, to)` adds only those from `from` up to `to`, and panics when they aren't all there.
- `t.slice(from, to)` runs up to, not including, `to`, and panics outside the string. It copies the bytes, so a small piece never keeps a large string in memory. `t.view(from, to)` [only points to them](../language/views.md).

## Bits
`bits` has `and`, `or`, `xor`, `not`, `shl`, `shr` and `sar` for any integer, and each returns the same type. `shr` fills with zeros, and `sar` with the top bit, whether the type has a sign or not: `bits.sar(-8, 1)` is -4, and `bits.sar(u8(128), 1)` is 192. A shift below 0, or by the width of the type or more, panics.

`bits.tag(&x)` says which variant a value is, counted from 0 in the order of the type.
