# Text of a program

## Names
- A name starting with a **capital** is a kind of thing: a type, an alternative, an interface. `Token`, `TokenList`.
- A name in **small letters**, with `_` between words, is a particular thing: a value, a variable, a function, a file. `token_count`. Constants are no exception.
- A name ending in **`!`** is a function that changes the thing left of its dot. The `!` is part of the name.
- A leading `_` keeps a definition private to its file. `_` alone means "not needed".
- A name cannot be defined where the same name is already visible. There is no shadowing.

Casing is checked by the compiler.

## Lines
- **A new line or a comma separates items**, in a file and in `{ }`, `( )` and `[ ]` alike. Empty lines and a separator before a closing bracket mean nothing.
- **A line goes on when it cannot end there, or when the next one cannot begin so.** It cannot end with one of `=` `:=` `->` `=>` `|` `.` `:` `,` an opening bracket, an operator, or a keyword that needs something after it.
- Spaces and indentation have no meaning.
- `//` starts a comment. A comment directly above a definition documents it.

## Brackets
| | |
|---|---|
| `{ }` | a block: lines run in order |
| `( )` | a group: things that belong together, with or without names |
| `[ ]` | a list `[1, 2, 3]`, or one item of it, `xs[0]` |

## Symbols
| Symbol | Reads as |
|---|---|
| `=` | names |
| `:=` | becomes |
| `:` | has type |
| `->` | gives |
| `=>` | then |
| `\|` | or a |
| `.` | of |
| `..` | up to, not including |
| `&` | a reference to |
| `?` | or leave the function with the failure |

## Keywords
`var` `if` `else` `for` `while` `break` `continue` `return` `is` `in` `and` `or` `not` `use` `interface` `any` `test`

There are 17.

## Operators
From tightest to loosest:

| Level | Operators |
|---|---|
| 1 | `-x` `&x` `&var x` |
| 2 | `*` `/` `%` |
| 3 | `+` `-` |
| 4 | `..` |
| 5 | `==` `!=` `<` `<=` `>` `>=` `is` |
| 6 | `not` |
| 7 | `and` `or` |

- Levels 1 to 3 are school arithmetic, read left to right.
- What people get wrong needs parentheses: mixing `and` with `or`, mixing `%` with `*`, `/` or another `%`, and comparing twice (`a < b < c`).
- Everything is worked out left to right: operands, arguments as written, parts of groups. In `place := value` the value comes first. `and` and `or` skip the right side when the left side decides.
- Bit operations are functions with names: `bits.both(a, b)`.

## Grammar
A separator is one or more new lines, or a comma with any new lines around it. `x,*` is any number of `x` with separators between them; one more is allowed at the end.

A line is read as an expression first. If `=`, `:=` or `=>` follows, that expression becomes the pattern, the place or the condition. So the reader never has to look ahead for them.

```grammar
file        = (use | test | kind | adds | named),*
use         = "use" name ("." name)*
test        = "test" text block
adds        = (name ".")* Name params_of? members
kind        = Name params_of? "=" (interface | type members?)
named       = name params_of? (":" type)? "=" expr
params_of   = "(" (Name (":" bound ("+" bound)*)?),* ")"
bound       = (name ".")* Name ("(" type,* ")")?
members     = "{" named,* "}"
interface   = "interface" "{" (name ":" type),* "}"

block       = "{" line,* "}"
line        = "var" name (":" type)? "=" expr
            | pattern (":" type)? "=" expr ("else" "=>" expr)?
            | place ":=" expr
            | expr "=>" expr
            | if | for | while | expr
if          = "if" expr block ("else" (if | block))?
for         = "for" pattern "in" expr block
while       = "while" expr block
place       = name ("." name | "[" expr "]")*

expr        = "return" expr? | "break" | "continue" | either
either      = both ("or" both)* | both ("and" both)*
both        = "not" both | compare
compare     = range (("==" | "!=" | "<" | "<=" | ">" | ">=") range)? | range "is" (pattern | choices)
choices     = "{" (pattern ("and" either)? "=>" result),* "}"
result      = place ":=" expr | expr
range       = sum (".." sum)?
sum         = product (("+" | "-") product)*
product     = prefix (("*" | "/") prefix)* | prefix "%" prefix
prefix      = ("-" | "&" "var"?) prefix | postfix
postfix     = atom ("." (name | Name) | "[" expr "]" | group | "?")*
atom        = number | character | text | "use" text | name | Name | group | block | list | function
group       = "(" ((name "=")? expr),* ")"
list        = "[" expr,* "]"
function    = params ("->" type)? block
params      = "(" ("&"? "var"? "self" | name ":" type),* ")"

pattern     = one ("|" one)*
one         = name | "_" | "-"? number | character | text | (name ".")* Name patterns? | patterns
patterns    = "(" ((name "=")? pattern),* ")"
type        = alternative ("|" alternative)+ | types "->" type | single
single      = "&" "var"? single | "any" single | (name ".")* Name types? | types
types       = "(" ((name ":")? type),* ")"
alternative = Name types?
```

- After `if`, `for ... in` and `while`, a `{` always opens the body. A condition that needs a block goes in parentheses.
- A `(` opens a function when it holds a `:` or `self` first, or when it is `()` followed by `->` or `{`.
- A group with one unnamed part is that part: `(a + b)` is `a + b`.
