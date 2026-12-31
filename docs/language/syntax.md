# Syntax

## Names
- A **capitalized** name is a type, a variant or an interface: `Token`, `TokenList`, `None`.
- A **lower case** name, with `_` between words, is a value, a variable, a function, a field or a file: `token_count`. Constants are no exception. The scalars and strings are lower case too: `int`, `u8`, `bool`, `str`.
- A name ending in **`!`** is a method that changes the thing left of its dot. The `!` is part of the name.
- `_` means "not needed".
- Two names in one function cannot be the same, and neither can two of one file. A name in a function can be the same as one outside of all functions, which it then hides.

Casing is checked by the compiler.

## Lines
- **A new line or a comma separates items**, in a file and in `{ }`, `( )` and `[ ]` alike. Empty lines and a separator before a closing bracket mean nothing.
- **A line goes on when it cannot end there, or the next cannot start.** A line cannot end with `:=` `=` `->` `=>` `|` `.` `:` `,`, an opening bracket, an operator, or a keyword that needs something after it. The next one cannot begin with one of these either, nor with `else`. `.method` goes on with the line in front of it, while `.Variant` begins an item.
- Spaces and indentation have no meaning.
- `//` starts a comment. A comment directly above a definition documents it.

## Brackets
| | |
|---|---|
| `{ }` | a block: lines run in order |
| `( )` | a tuple: things that belong together, with or without names |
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
| `..` | up to, not including |
| `&` | a reference to |
| `?` | or leave the function with the failure |

## Keywords
`mut` `if` `else` `for` `while` `break` `continue` `return` `is` `in` `and` `or` `not` `use` `interface` `any` `test` `pub` `priv` `self`

`self` is one as well: the first parameter of a function of a type, and nothing else can be called so. That makes 20.

## Operators
From tightest to loosest:

| Level | Operators |
|---|---|
| 1 | `-x` `&x` `&mut x` |
| 2 | `*` `/` `%` |
| 3 | `+` `-` |
| 4 | `..` |
| 5 | `==` `!=` `<` `<=` `>` `>=` `is` |
| 6 | `not` |
| 7 | `and` `or` |

- Levels 1 to 3 are school arithmetic, read left to right.
- What people get wrong needs parentheses: mixing `and` with `or`, mixing `%` with `*`, `/` or another `%`, and comparing twice (`a < b < c`).
- Everything is worked out left to right: operands, arguments as written, fields of tuples. In `place = value` the value comes first. `and` and `or` skip the right side when the left side decides.
- Bit operations are functions with names: `bits.and(a, b)`.

## Grammar
`word` is any of the keywords. A separator is one or more new lines, or a comma with any new lines around it. `x,*` is any number of `x` with separators between them; one more is allowed at the end.

A line is read as an expression first. If `:`, `:=`, `=` or `=>` follows, that expression becomes the pattern, the place or the condition. So the reader never has to look ahead for them.

```grammar
file        = pub? (attribute* (use | test | adds | pub? (typedef | named))),*
pub         = "pub" ("(" (name ("." name)*),* ")")?
attribute   = "@" prefix
use         = "use" used | name ":=" "use" name ("." name)*
used        = name ("." name)* ("." Name | "." "(" used,* ")")?
test        = "test" string block
init        = ":=" expr | ":" type "=" expr
adds        = (name ".")* (Name | name) params_of? members
typedef     = (Name | name) params_of? ":=" (interface | "priv"? type members?)
named       = name params_of? (init | ":" type)
params_of   = "(" (Name (":" bound ("+" bound)*)? ("=" type)?),* ")"
bound       = (name ".")* Name ("(" type,* ")")?
members     = "{" (attribute* pub? (name | word | sign) params_of? ":=" function),* "}"
interface   = "interface" "{" ((name | word | sign) ":" type),* "}"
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

## Depth
At most 256 levels stand inside each other, and more is refused as `grammar.depth.limit`. A level is added by each value, type or pattern inside another, each block of a line (one that is a value counts as that value), each sign in front such as `not` or `&`, and each step of a chain such as `a.b()[0]`. A step puts everything left of it one level down. A string in a `{ }` of a string is one too. What is written side by side does not count: the lines of a block, the items of a list, the operands of `a + b + c`, the ways of `else if`.
