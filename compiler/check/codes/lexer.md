# Characters and words

## `lexer.escape.unknown`
An escape in a string does not exist.

```
path := "C:\new\quiet"
```

## `lexer.escape.digits`
`\x` is not followed by two hex digits.

```
bell := "\x7"
```

## `lexer.number.invalid`
A number is badly written.

```
mask := 0xFG
```

## `lexer.number.digits`
A digit has to stand in front of a dot, or behind one.

```
half := 1.
```

## `lexer.number.range`
A number does not fit its type.

```
limit: u8 = 256
```

## `lexer.number.inexact`
A float cannot be exactly the whole number that is written.

```
main := () { x: f32 = 16777217, _ = x }
```

## `lexer.character.size`
A character is not one byte.

```
comma := ',,'
```

## `lexer.string.unclosed`
A string does not end on its line.

```
name := "Ada
```

## `lexer.string.brace`
A `{` or `}` that is meant as a character has no `\`.

```
end := "}"
```

## `lexer.string.quote`
A string inside `{ }` of another one is not closed.

```
main := (sys: System) { sys.stdout.print("{int.parse(\"1\").or(0)}") }
```

## `lexer.symbol.unknown`
A symbol has no meaning.

```
mask := 6 ^ 2
```

## `lexer.source.encoding`
A source has a byte that is no part of a character.
