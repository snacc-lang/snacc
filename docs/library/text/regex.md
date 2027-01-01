# std.regex

Regular expressions with the syntax and behavior of [RE2](https://github.com/google/re2/wiki/Syntax)
and the Rust crate `regex`. A search finds the leftmost match, and among those the one Perl would
pick. There are no backreferences and no lookaround, so for every pattern the search time is linear.

```
use std.regex

pair := regex.new("(?<key>\\w+)=(?<value>\\d+)")
```

## Making a pattern

`regex.new(pattern)` takes a pattern written in the source, such as `pair` above. It is compiled
while the program is built, and a wrong one is a compile error that points into the pattern.

`regex.parse(pattern)` is for a user's pattern. It returns a `Result` whose `Error` has the fault,
byte, line and column. It never panics, and refuses patterns that are too large: over 200 nested
groups, 1000 groups with the whole match as one, a repeat count over 100_000, or 500_000 states.

## Searching

| Call | Gives |
|---|---|
| `is_match(text)` | whether there is a match |
| `find(text)` | the first one, as a `Match` with `start` and `end` |
| `find_all(text)` | all matches that don't overlap, one by one |
| `count(text)` | how many there are, faster than iterating over them |
| `captures(text)`, `captures_all(text)` | the groups, read with `get(1)`, `named("key")` or `span(1)`. `expand("$2 $1")` fills in a replacement |
| `str()` | the pattern as it was written, without its flags |
| `groups()`, `group("key")`, `name(2)` | the number of groups, the number of a name, the name of a number |
| `split(text)` | the pieces between the matches |
| `replace(text, with)` | replaces matches. `with` can use `$1`, `$name`, `${name}` and `$$`. `limit` stops after the first few |
| `replace_by(text, with)` | replaces each match with what a function returns |
| `searcher()` | a `Searcher` for many searches in a row: `is_match!`, `find!`, `captures!`, and `find_all!`, which returns a list |

`regex.escape(text)` returns a pattern that matches the text literally.

A search takes a `str` or a `List(u8)`. Pass `from` and `to` to search only a part; anchors and
word boundaries still see the whole text. Positions are byte offsets, and a match never begins or
ends in the middle of a character. You can search bytes that are not UTF-8: a byte that is part of
no character matches no class of a pattern with `u`, is not a word character, and `\B` holds on
neither side of it.

## Pattern syntax

| Syntax | Matches |
|---|---|
| `[a-z]`, `[^..]`, `[[:alpha:]]` | a character class, or its negation. Inside a class, `&&`, `--` and `~~` combine sets |
| `.`, `\d \w \s` | any character, digit, word character, space. `\D \W \S` are the negations |
| `\p{Greek}`, `\pL`, `\P{..}` | a general category, script or property that [`unicode.ranges`](unicode.md) knows; `\P` negates |
| `^ $ \A \z` | the start and end |
| `\b \B \< \>` | word boundaries, also `\b{start}`, `\b{end}`, `\b{start-half}`, `\b{end-half}` |
| `*`, `+`, `?`, `{2,5}` | repetition, lazy with a `?` after it |
| `(..)`, `(?:..)`, `(?<name>..)`, `\|` | a group, a group that captures nothing, a named group, either side |

There is no `R` flag: lines end at `\n`. Flags go inline as `(?i)` or `(?i:..)`, or as fields of `regex.Flags`:

| Inline | Field | Effect |
|---|---|---|
| `i` | `caseless` | letters match in either case |
| `m` | `multiline` | `^` and `$` also match at line ends |
| `s` | `dotall` | `.` also matches a line end |
| `x` | `verbose` | spaces and `#` comments in the pattern are ignored |
| `u` | `unicode` | classes, boundaries and case know all of Unicode, not only ASCII. On by default |
| `U` | `ungreedy` | swaps greedy and lazy |
| | `linewise` | for searching line by line: nothing matches a line end, and a pattern that needs one is refused |

## Speed

- A search takes one step per byte of the text, times the size of the pattern in the worst case.
- `find_all` is linear as a whole, even when each match needs a long lookahead: `(?:A.*Z|A)` on
  many `A`s reads the rest of the text once for all of them.
- Reading the groups of a match costs its length times the size of the pattern.
- A `Regex` never changes, so you can share it. When a pattern has too many states to build in
  advance, or comes from `parse`, states are built during the search and kept in the iterator or
  `Searcher` that you hold.

## Example

```test
use std.regex
use std.strings

pair := regex.new("(?<key>\\w+)=(?<value>\\d+)")

test "finding" {
    line := "a=1 b=22"
    pair.is_match("a=1")
    pair.find("x a=1 b=2") == Some(regex.Match(2, 5))
    pair.count("a=1 b=2") == 2
    pair.find("a=1 b=2", from = 3) == Some(regex.Match(4, 7))
    mut all := pair.find_all(line)
    all.next!() is Some(regex.Match(0, 3))
    all.next!().map((one) { one.len() }) == Some(4)
    all.next!() is None
}

value := (line: &str) -> Option(str) { pair.captures(line)?.named("value") }
key := (line: &str) -> Option(str) { pair.captures(line)?.get(1) }
place := (line: &str) -> Option(regex.Match) { pair.captures(line)?.span(2) }

test "groups" {
    pair.groups() == 3
    pair.group("value") == Some(2)
    pair.name(2) == Some("value") and pair.name(0) == None
    value("n=42") == Some("42")
    key("n=42") == Some("n")
    place("n=42") == Some(regex.Match(2, 4))
    mut keys: List(str) = []
    line := "a=1 b=2"
    mut all := pair.captures_all(line)
    while all.next!() is Some(found) { keys.push!(found.get(1).or("")) }
    keys == ["a", "b"]
}

test "splitting and replacing" {
    regex.new("\\s*,\\s*").split("a , b,c") == ["a", "b", "c"]
    pair.replace("a=1, b=2", "$value:$\{key\}") == "1:a, 2:b"
    pair.replace("a=1, b=2", "$$", most = 1) == "$, b=2"
    pair.captures("a=1").map((found) { found.expand("$2=$key") }) == Some("1=a")
    pair.replace_by("a=1", (found) { found.get(0).or("").upper() }) == "A=1"
}

test "a pattern that is only known now" {
    regex.parse("a+").map((one) { one.count("aa b a") }) is Ok(2)
    regex.parse("(a") is Err(_)
    regex.escape("1+1=2?") == "1\\+1=2\\?"
    regex.new("straße", regex.Flags(caseless = True)).is_match("STRAẞE")
}

test "many searches with one memory" {
    mut search := pair.searcher()
    search.is_match!("a=1")
    search.find!("b=2") == Some(regex.Match(0, 3))
    search.find_all!("a=1 b=2") == [regex.Match(0, 3), regex.Match(4, 7)]
    search.captures!("c=3") is Some(found) and found.get(1) == Some("c")
}

test "where a pattern is wrong" {
    regex.parse("ab(?=c)") is Err(_)
}
```

A wrong pattern in the source stops the build. `regex.parse` reports it with the same message:

```
use std.regex

main := (sys: System) {
    if regex.parse("ab(?=c)") is Err(why) { sys.stdout.print("{why}") }
}
```

```output
line 1, column 3: lookahead and lookbehind are not supported
  ab(?=c)
    ^
```
