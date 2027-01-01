# Syntax

How names, lines, symbols and operators are written, and the full grammar at the end.

## Names
| Name | Is |
|---|---|
| `Token`, `TokenList`, `None` | capitalized: a type, a variant or an interface |
| `token_count`, `int`, `str` | lower case with `_`: a value, variable, function, field or file. Constants and the built-in scalars and strings too |
| `push!` | ending in `!`: a [method that changes](types.md#methods) what's left of its dot. The `!` is part of the name |
| `_` | takes a value that you do not use |

The compiler checks the casing. Two names in one function can't be the same, and neither can two in one file. A name in a function [can hide](functions.md#surrounding-names) one outside all functions.

## Lines
**A new line or a comma separates items**, in a file and in `{ }`, `( )` and `[ ]` alike. Empty lines and a separator before a closing bracket mean nothing. Spaces and indentation have no meaning.

`//` starts a comment. A comment directly above a definition documents it.

A line continues on the next one when it can't end there, or the next one can't start:

- A line can't end with `:=` `=` `->` `=>` `|` `.` `:` `,`, an opening bracket, an operator, or a keyword that needs something after it.
- The next line can't begin with one of these either, nor with `else`.
- `.method` continues the line before it, while `.Variant` begins an item.

## Brackets
| Brackets | Hold |
|---|---|
| `{ }` | a block: lines run in order |
| `( )` | a tuple: values that belong together, with or without names |
| `[ ]` | a list `[1, 2, 3]`, or one item of it, `xs[0]` |

## Symbols
| Symbol | Reads as |
|---|---|
| `:` | a new name, and its type |
| `=` | gets the value |
| `:=` | both, with the type left out |
| `->` | gives |
| `=>` | then |
| `\|` | or a |
| `.` | of |
| `..`, `..=` | up to, without the end and with it |
| `&` | a reference to |
| `?` | or leave the function with the failure |
| `@` | [while compiling](compile.md), or an [attribute](reflection.md#attributes) |

## Keywords
`mut` `if` `else` `for` `while` `break` `continue` `return` `is` `in` `and` `or` `not` `use` `interface` `any` `test` `pub` `priv` `self`

That makes 20. `self` is the first parameter of a function of a type, and nothing else can be called that.

## Operators
From tightest to loosest:

| Level | Operators |
|---|---|
| 1 | `-x` `&x` `&mut x` `@x` |
| 2 | `*` `/` `%` `*%` |
| 3 | `+` `-` `+%` `-%` |
| 4 | `..` `..=` |
| 5 | `==` `!=` `<` `<=` `>` `>=` `is` |
| 6 | `not` |
| 7 | `and` `or` |

Levels 1 to 3 are ordinary arithmetic, read left to right. Mixes that are easy to get wrong need parentheses:

- `and` with `or`
- `%` with `*`, `/` or another `%`
- two comparisons in a row (`a < b < c`)

Everything is evaluated left to right: operands, arguments as written, fields of tuples, also in `xs[i()].set!(j())` and `xs[i()] = j()`. Only the place is looked up last, with what `j` left there: if `j` makes `xs` shorter, the index can be out of bounds. `and` and `or` skip the right side when the left side decides.

Bit operations are functions with names: `bits.and(a, b)`.

## Depth
You can nest at most 256 levels, and more is refused as `grammar.depth.limit`. A level is added by:

- each value, type or pattern inside another
- each block of a line (one that is a value counts as that value)
- each sign in front, such as `not` or `&`
- each step of a chain such as `a.b()[0]`, which puts everything left of it one level down
- a string in a `{ }` of a string

What is written side by side doesn't count: the lines of a block, the items of a list, the operands of `a + b + c`, the branches of `else if`.

## Grammar
`word` is any of the keywords. A separator is one or more new lines, or a comma with any new lines around it. `x,*` is any number of `x` with separators between them, and one more is allowed at the end.

A line is read as an expression first. If `:`, `:=`, `=` or `=>` follows, that expression becomes the pattern, the place or the condition.

```grammar
file        = pub? (attribute* (use | test | adds | pub? (typedef | named))),*
pub         = "pub" ("(" (name ("." name)*),* ")")?
attribute   = "@" prefix
use         = "use" used | name ":=" "use" name ("." name)*
used        = name ("." name)* ("." Name | "." "(" used,* ")")?
test        = "test" string block
init        = ":=" expr | ":" type "=" expr
adds        = (name ".")* (Name | name) params_of? (claims members? | members)
typedef     = (Name | name) params_of? ":=" (interface | "priv"? type claims? members?)
named       = name params_of? (init | ":" type)
params_of   = "(" (Name (":" bound ("+" bound)*)? ("=" type)?),* ")"
bound       = (name ".")* Name ("(" type,* ")")?
members     = "{" (attribute* pub? (name | word | sign) params_of? ":=" function),* "}"
interface   = "interface" "{" ((name | word | sign) ":" type),* "}"
claims      = "is" bound ("+" bound)*
sign        = "+" | "-" | "*" | "/" | "%" | "+%" | "-%" | "*%" | "<" | "=="

block       = "{" line,* "}"
line        = "mut" name init
            | pattern init ("else" "=>" expr)?
            | place becomes expr
            | expr "=>" expr
            | if | for | while | expr
if          = "if" expr block ("else" (if | block))?
for         = "for" pattern "in" expr block
while       = "while" expr? block
place       = (name | postfix tuple) ("." name | ".@" name | "[" expr "]")*

expr        = "return" expr? | "break" | "continue" | either
either      = both ("or" both)* | both ("and" both)*
both        = "not" both | compare
compare     = (name ".")* Name "is" (type | kinds) | range (("==" | "!=" | "<" | "<=" | ">" | ">=") range)? | range "is" (pattern | cases)
cases       = "{" (pattern ("and" either)? "=>" result),* "}"
kinds       = "{" ((type | "_") ("and" either)? "=>" result),* "}"
result      = place becomes expr | expr
becomes     = "=" | "+=" | "-=" | "*=" | "/=" | "%=" | "+%=" | "-%=" | "*%="
range       = sum ((".." | "..=") sum)?
sum         = product (("+" | "-" | "+%" | "-%") product)*
product     = prefix (("*" | "*%" | "/") prefix)* | prefix "%" prefix
prefix      = ("-" | "@" | "&" "mut"?) prefix | postfix
postfix     = atom ("." (name | word | Name) | "." "@" name | "[" expr "]" | tuple | "?")*
atom        = number | character | string | "use" string | name | Name | tuple | block | list | function
tuple       = "(" ((name "=")? expr | for),* ")"
list        = "[" expr,* "]"
function    = params ("->" type)? block
params      = "(" ("&"? "mut"? "self" | name (":" type ("=" expr)?)?),* ")"

pattern     = one ("|" one)*
one         = name | "_" | number_of ((".." | "..=") number_of)? | string | (name ".")* (Name ".")? Name patterns? | patterns
number_of   = "-"? number | character
patterns    = "(" ((name "=")? pattern),* ".."? ")"
type        = attribute* variant ("|" attribute* variant)+ | types "->" type | single
single      = "&" "mut"? single | "any" single | (name ".")* (Name | name) types? | types | sum
types       = "(" (attribute* (type | name ":" type ("=" expr)?)),* ")"
variant     = Name types?
```

- After `if`, `for ... in` and `while`, a `{` always opens the body. A condition that needs a block goes in parentheses.
- A `(` opens a function when a name with a `:` comes first, or a `self` that ends there or goes on with such a name. `()` and `(self)` open one when `->` or `{` follows.
- A `sum` where a type stands is a [value of a type](generics.md#values). It begins with a number, a `-`, or a small name with an operator behind it, and has only numbers, names, parentheses and `+ - * / %` in it.
- A tuple with one unnamed field is that field: `(a + b)` is `a + b`.
