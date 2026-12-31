# Library

These names come from `core`, which every file can see. Nothing else is there before you write it.

| Name | Meaning |
|---|---|
| `int`, `i8` to `i64`, `u8` to `u64`, `str`, `List(T)`, `Array(T, n)` | see [values](values.md) |
| `bool := True \| False` | the value of a condition |
| `Option(T) := Some(T) \| None` | something that may be missing |
| `Result(T = (), E = any Error) := Ok(T) \| Err(E)` | something that may fail, and why: [errors](errors.md) |
| `Rc(T)` | a value with several owners |
| `System` | what `main` is given |
| `Ord` | interface: `<: (&self, &Self) -> bool` |
| `Eq` | interface without functions: every type that `==` can compare fits it |
| `Enum` | interface without functions: every type of variants fits it |
| `Integer` | interface without functions: every type of [integers](values.md#integers) fits it, and what is bound by it counts and compares like one |
| `Float` | the same for `f32` and `f64` |
| `Number` | the same for every integer and every float |
| `Error` | interface: `str: (&self) -> str` |
| `Never` | what a function gives that does not come back |
| `exit(code: u8) -> Never` | ends the program with this code |
| `panic(message: str) -> Never` | ends it with 101 and a message, for what should not happen |
| `replace(place: &mut T, new: T) -> T` | puts `new` in the place and gives what was there, so that a field can be taken out of what is only borrowed |

| On | Functions |
|---|---|
| every type | `x.str()`, see [below](#every-value-as-a-string), and `x.copy()`, unless it has a [`drop!`](types.md#owning-something) |
| `Rc(T)` | `s.value()`, a `&T`, and `s.swap!(other) -> Option(T)` |
| every integer | `n.str()`, and on the type `u16.parse(&t) -> Option(u16)`, `u16.from(n)`, `u16.truncate(n)`, `u16.min()`, `u16.max()` |
| `f32`, `f64` | `x.str()`, `x.fixed(2)` with so many digits behind the point, `x.abs()`, `x.sqrt()`, `x.floor()`, `x.ceil()`, `x.trunc()`, `x.round()`, `x.is_nan()`, `x.is_finite()`, `x.total_cmp(&y)` for a [total order](values.md#floats), `x.bits()`, and on the type `f64.parse(&t) -> Option(f64)`, which reads all that `str` gives, `inf` and `nan` too, `f64.from_bits(n)`, `f64.max()`, `f64.inf()`, `f64.nan()` |
| `bool` | `b.str()` |
| `Option(T)`, `Result(T, E)` | [`or`, `map`, `map_err`, `context`, `ok`, `ok_or`, `expect`](errors.md#handling-one) |
| `str` | `t.str()`, `t.len()` in bytes, `t.get(i) -> Option(u8)`, `t[i]`, `t.slice(from, to)`, `t.bytes() -> List(u8)`, `t < u` byte by byte, `t.control_len(i)`, how many bytes the character has that starts there if a terminal obeys it or text around it changes its direction, else 0, and on the type `str.from(&bytes)` and `str.from_slice(&bytes, from, to)`, which takes a part of them |
| `List(u8)` | `xs.push_str!(&t)` adds the bytes of a string, `xs.push_slice!(&t, from, to)` those from `from` up to `to`, and `xs.push_int!(n)` the digits of an integer, without making one |
| `Array(T, n)` | `n` items side by side, where the value itself stands: `key: Array(u8, 32) = Array.repeat(0)`, `Array.from(&list, at)`, and a literal `[1, 2, 3]` where one is wanted. `a.len()`, `a.get(i)`, `a[i]`, `a.swap!(one, other)`, `a.list()`. All of it takes a megabyte at most |
| `Simd(T, n)` | `n` numbers that are worked on at once, a power of two: see [lanes](lanes.md) |
| `List(T)` | `List.repeat(0, 9)`, each item a copy of the first, `xs.len()`, `xs.get(i)`, `xs[i]`, `xs.push!(item)`, `xs.pop!() -> Option(T)`, `xs.truncate!(len)`, `xs.swap!(one, other)`, `xs.pushed(item) -> List(T)`, which takes the list and gives it back one longer |

## Every value as a string
Every value has `str`, and can stand in a string: `"{config}"`. That only looks at it. A type says how it looks with a `str` of its own. Any other is shown as it would be written in a program, with all of its fields:

```
Task := (id: int, title: str, tags: List(str))
line := (task: &Task) -> str { "{task}" }  // Task(id = 1, title = "tea", tags = ["home"])
```

A string on its own has no quotes, and one inside of something else does. So any value can be the error of a `Result`, and `Error` is what all of them fit. Bytes are a list of numbers and look like one: `str.from(&bytes)` makes a string of them.

## When it stops
A program that panics says why, and then where, on the standard error output:

```grammar
panic: index 7 out of bounds: length 3 [index.item.bounds]
  main.sn:12:9 in total
  main.sn:30:5 in main
```

The first place is the operation that panicked, then each call that led there, up to `main`. A call whose function is written out where it is called is still listed. What happens inside `core` is not: the first place is the one that called it. Of more than fifteen places the first ten and the last five are listed, with the number of the others between them.

`xs.get(i)` is an `Option(&T)`, which is [read](references.md#references) as an `Option(T)` when `T` is copied freely. `t.slice(from, to)` runs up to, not including, `to`, and panics outside the string. It copies its bytes, unless that is all of the string or none of it, so a small piece never keeps a large string in memory.

`bits` works on the bits of any integer, and gives the same type: `and`, `or`, `xor`, `not`, `shl` and `shr`, which fills with zeros. A shift below 0, or by as many bits as there are, panics.

`bits.tag(&x)` says which variant a value is, counted from 0 in the order of its type.

`xs.has(&item)` says whether an item that is equal stands in the list. `xs.reserve!(more)` makes room in a list for so many more items, and `xs.extend!(&other)` adds a copy of every item of another one. `xs.extend_slice!(&other, from, to)` adds only those from `from` up to `to`, and stops the program when they are not all there.

## System
Only `main` gets the one `System`. Nobody can make or copy one. Everything outside of the program is a field of it:

| Field | Is | See |
|---|---|---|
| `stdin`, `stdout`, `stderr` | the streams | [std.io](system.md#stdio) |
| `fs` | the directory from which every path leads anywhere | [std.fs](system.md#stdfs) |
| `net` | other machines | [std.net](system.md#stdnet) |
| `clock`, `random` | time, and what nobody can know before | [std.time](time.md#stdtime), [std.random](system.md#stdrandom) |
| `process`, `env` | other programs, and the settings of the shell | [std.process](process.md#stdprocess) |
| `signals` | what asks this program to end, such as Ctrl-C | [std.process](process.md#signals-to-this-program) |

`sys.args()` is a `List(str)` with what follows the name of the program where it was started. `sys.name()` is that name without its directory. `sys.cwd()` is a `Result(str, io.Error)`: the directory where that was, from the root. `sys.cores()` is how many cores the program may use.
