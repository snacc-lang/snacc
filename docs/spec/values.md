# Values

## Definitions
`name = value` is the way to define anything: a number, a function, a type. A definition never changes.

```
limit = 64
double = (n: Int) -> Int { n * 2 }
Color = Red | Green | Blue
```

In a file, order does not matter. In a block, a name exists from the next line onward. The type may be written, `limit: Int = 64`, and is worked out otherwise from how the value is made and used. If that is not enough, the compiler asks.

The left side can be a pattern: `(value, stop) = pair`.

## Variables
`var` makes a name that can change, and `:=` changes it. A file has no variables.

```
var count = 0
count := count + 1
```

The place can be a part: `point.x := 3`, `xs[0] := 9`.

## Numbers
- `Int` is a whole number of 64 bits, with sign. `Byte` is 0 to 255.
- A result that does not fit **stops the program**, and so does dividing by zero. Wrapping is asked for by name: `bits.add(a, b)`.
- `/` drops the fraction, toward zero. `%` is what is left, with the sign of the left side: `-7 / 2` is `-3`, `-7 % 2` is `-1`.
- Both sides of an operator have the same type. `c.int()` turns a `Byte` into an `Int`; `n.byte()` gives an `Option(Byte)`.
- `1_000`, `0xFF` and `0b1010` are numbers. They are an `Int`, or a `Byte` where one is needed. `'a'` is the `Byte` of that character.

## Text
`Text` is a read-only run of bytes, normally UTF-8. It never changes, so copying one copies no bytes; `t.part(from, to)` copies its part, so a small part never keeps a large text.

`"line {n}"` puts a value in the text: `{n}` is a block, and its value's `text()` goes there. That is also how texts are joined:

```
greeting = (first: Text, last: Text) -> Text { "hello {first} {last}" }
both = (a: Text, b: Text) -> Text { "{a}{b}" }
```

There is no `+` for texts: `+` is arithmetic, and one way to write it is enough.

Escapes are `\n \t \" \' \\ \{ \}` and `\xFF`, in texts and characters alike.

## Lists
`List(T)` holds any number of `T`: `[1, 2, 3]`, `[]`. It grows with `xs.push!(4)`, and `xs.swap!(i, j)` lets two items change places. `xs[i]` counts from 0 and **stops the program** outside the list; `xs.get(i)` gives an `Option`.

## Groups
A group holds things that belong together. Names are optional, for all parts or none.

```
pair = (3, 4)
point = (x = 3, y = 4)
sum = point.x + point.y
```

Its type looks the same: `(Int, Int)`, `(x: Int, y: Int)`. The order is part of the type: `(y: Int, x: Int)` is another one. The empty group `()` means "nothing to say".

## Equality
`==` compares contents, also through references. It works for every type that holds no functions and no `any`, and it cannot be redefined. A type parameter says so with a bound: `same(T: Equal)`. `bits.hash(&a)` gives one `Int` for such a value, the same for two that are equal. It is no secret and may differ from one version to the next.
