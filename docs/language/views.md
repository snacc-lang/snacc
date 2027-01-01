# Pieces of text and lists

A `View(str)` is a piece of a string, and a `View(List(T))` a piece of a list. It has the same words as what it is a piece of, so making one copies nothing and allocates nothing. It owns nothing, and it can't outlive or see changes of what it was made of.

`text.view(from, to)` and `list.view(from, to)` make one. `split`, `lines`, `words`, `cut`, `cut_last`, `trim`, `strip_prefix` and the like of `std.strings` give views of the string they are called on.

```
use std.strings

// A function that takes `&str` takes a piece too.
long := (word: &str) -> bool { word.len() > 3 }

words_of := (line: &str) -> str {
    mut kept: List(View(str)) = []
    for word in line.split(" ") { if long(word) { kept.push!(word) } }
    "{kept}"
}

test "pieces of a line" {
    line := "the quick brown fox"
    words_of(&line) == "[\"quick\", \"brown\"]"
}
```

## Where a view goes
- Where a `&str` is wanted, a view is taken as it is.
- Where a `str` is wanted, such as a field of that type, the view is copied. `.copy()` does the same.
- A `List`, a record, a `Map` key and an `Option` can hold a view. Their type says so, as in `List(View(str))`.
- A function can give a view of what it was given a `&` of, never of something of its own.

A name that a pattern gives for a whole view, as `w` in `word is w`, is that view again. Nothing is copied, and `w` borrows what `word` borrows.

## Keeping the text around
A view borrows what it is a piece of, by the rules for [references](references.md). While it is needed, the string can't change.

**A view of a `str` that `is`, a pattern or `for` found in a value that stays is a view of that value**, as a view of a field is, and so is one of a field of a record that they copied out of it. So it can live on after the name:

```
first_letters := (words: &List(str)) -> str {
    mut firsts: List(View(str)) = []
    for word in words { firsts.push!(word.view(0, 1)) }
    "{firsts}"
}

test "views outlive the name that they were made with" {
    first_letters(&["one", "two"]) == "[\"o\", \"t\"]"
}
```

```wrong
main := (sys: System) {
    mut line := "one two"
    line = "{line}!"
    head := line.view(0, 3)
    line = "three"
    sys.stdout.print(head)
}
```

```refused
main.sn:5:5: cannot change `line` while it is borrowed [borrow.value.busy]
  5 |     line = "three"
    |     ^^^^^^^^^^^^^^
  borrowed here
    4 |     head := line.view(0, 3)
      |                  ^^^^
      |     ^^^^ `head` may hold the borrow
  `head` is used later
    6 |     sys.stdout.print(head)
      |                      ^^^^
```

To keep a piece longer than its text, copy it: `name: str = line.view(0, 3)`. The copy is the only allocation.
