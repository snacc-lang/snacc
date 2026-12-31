# Visibility

A definition is for its own file until it says `pub`.

```parts
pub parse := (text: &str) -> Shape { build(tokens(text)) }
pub(parser, check.facts) build := (all: List(Token)) -> Shape { Shape(all.len()) }
tokens := (text: &str) -> List(Token) { [] }
```

If you forget the word, you get a refusal and not an open door. Rust, Go and Zig start from private too.

## `pub` with names
Between "this file" and "everybody" there is a lot of code that is for one part of a program. In our own compiler that is a third of everything that other files use. `pub(parser)` says who that is, so the line tells you who breaks when you change it, and a new user has to be added there on purpose.

## No underscore
Private names used to begin with `_`. Then a function that a second file started to use had to be renamed in every place. A name says what a thing is, and who may use it is another question. Today `_` only means "not used".

## Fields are open
A field is as visible as its type, and `priv` closes it. Most records are only data, and with private fields nearly each of them would need a `pub` on every line. A type that has a rule to keep closes all of its fields at once: `pub File := priv (handle: int, path: str)`.

There is no "others can read this but not change it". `&` and `&mut` say that already.

## What a package shows
`package.sn` lists it, and nothing in the sources says "for other packages". Two places could disagree. See [packages](../tools/packages.md).
