# Values

## Definitions
`name: type = value` is the way to define anything: a number, a function, a type. The type can be left out, and then the two signs meet: `name := value`. A definition never changes.

```
limit := 64
double := (n: int) -> int { n * 2 }
Color := Red | Green | Blue
```

In a file, order does not matter. In a block, a name exists from the next line onward. A type that is left out is worked out from how the value is made and used. If that is not enough, the compiler asks.

The left side can be a pattern: `(value, panic) := pair`.

## Variables
`:` always brings a new name, and `=` alone gives a value to one that is there. `var` makes a name that can change. A file has no variables.

```
var count := 0
count = count + 1
```

The place can be a field or an item: `point.x = 3`, `xs[0] = 9`.

## Numbers
- `int` is a whole number of 64 bits, with sign. `u8` is 0 to 255.
- A result that does not fit **panics**, and so does dividing by zero. Wrapping is asked for by name: `bits.add(a, b)`.
- `/` drops the fraction, toward zero. `%` is what is left, with the sign of the left side: `-7 / 2` is `-3`, `-7 % 2` is `-1`.
- Both sides of an operator have the same type. `c.int()` turns a `u8` into an `int`; `n.byte()` gives an `Option(u8)`.
- `1_000`, `0xFF` and `0b1010` are numbers. They are an `int`, or a `u8` where one is needed. `'a'` is the `u8` of that character.

## str
`str` is a read-only run of bytes, normally UTF-8. It never changes, so copying one copies no bytes; `t.slice(from, to)` copies what it gives, so a small piece never keeps a large string.

`"line {n}"` puts a value in the string: `{n}` is a block, and its value's `str()` goes there. That is also how strings are joined:

```
greeting := (first: str, last: str) -> str { "hello {first} {last}" }
both := (a: str, b: str) -> str { "{a}{b}" }
```

There is no `+` for strings: `+` is arithmetic, and one way to write it is enough.

Escapes are `\n \t \" \' \\ \{ \}` and `\xFF`, in strings and characters alike.

## Lists
`List(T)` holds any number of `T`: `[1, 2, 3]`, `[]`. It grows with `xs.push!(4)`, and `xs.swap!(i, j)` lets two items change places. `xs[i]` counts from 0 and **panics** outside the list; `xs.get(i)` gives an `Option`.

## Tuples
A tuple holds things that belong together. Names are optional, for all fields or none.

```
pair := (3, 4)
point := (x = 3, y = 4)
sum := point.x + point.y
```

Its type looks the same: `(int, int)`, `(x: int, y: int)`. The order is part of the type: `(y: int, x: int)` is another one. The empty tuple `()` means "nothing to say".

## Equality
`==` compares contents, also through references. It works for every type that holds no functions and no `any`, and it cannot be redefined. A type parameter says so with a bound: `same(T: Eq)`. `bits.hash(&a)` gives one `int` for such a value, the same for two that are equal. It is no secret and may differ from one version to the next.
