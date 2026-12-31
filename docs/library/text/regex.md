# std.regex

`std.regex` has the syntax and the meaning of [RE2](https://github.com/google/re2/wiki/Syntax) and
the Rust crate `regex`: the first match from the left, and of those the one that Perl would take,
without backreferences and lookaround. The time of a search grows with the text and no faster, for
every pattern. Programs for every function are in [examples/regex.md](#example).

```
use std.regex

pair := regex.new("(?<key>\\w+)=(?<value>\\d+)")
```

## Patterns

- A pattern that stands in the source, as `pair` above, is worked out while the program is built.
  A wrong one is an error of the compiler, which shows the place in the pattern.
- `regex.parse` is for a pattern of a user, and gives an `Error` with the fault, the byte, the line
  and the column. It never panics, and refuses what would be too large: 200 groups in one another,
  1000 groups, counts over 100000, and 500000 states.
- Characters, classes `[a-z]`, `[^..]`, `[[:alpha:]]`, `&&`, `--`, `~~`, `.`, `\d \w \s` and their
  negations, `\p{Greek}`, `\pL`, `\P{..}` with general categories, scripts and the properties that
  `std.unicode.ranges` names.
- `^ $ \A \z \b \B \< \>`, `\b{start}`, `\b{end}`, `\b{start-half}`, `\b{end-half}`.
- `*`, `+`, `?`, `{2,5}`, each lazy with `?` behind it. `(..)`, `(?:..)`, `(?<name>..)`, `|`.
- Flags `i m s x u U`, inline as `(?i)` and `(?i:..)`, and as fields of `regex.Flags`:
  `caseless`, `multiline`, `dotall`, `verbose`, `unicode`, `ungreedy`. `linewise` is for a search
  through lines: nothing matches a line end, and a pattern that asks for one is refused.
- There is no flag `R`: a line ends at `\n`.

## Texts

A search takes a `str` or a `List(u8)`, and `from` and `to` to search a part, where anchors and
boundaries still see the whole. Places are in bytes. A match never begins or ends inside of a
character. Bytes that are not UTF-8 can be searched: a byte that is part of no character matches no
class of a pattern with `u`, is no word character, and `\B` holds on neither side of it.

## Searching

| Call | Gives |
|---|---|
| `is_match(text)` | whether there is a match |
| `find(text)` | the first one, as a `Match` with `start` and `end` |
| `find_all(text)` | all of them, one by one, none in another |
| `count(text)` | how many, faster than going through them |
| `captures(text)`, `captures_all(text)` | the groups, by `get(1)`, `named("key")`, `span(1)`, and `expand("$2 $1")` for what a replacement gives |
| `groups()`, `group("key")`, `name(2)` | how many groups a pattern has, the number of a name, and the name of a number |
| `split(text)` | the pieces between the matches |
| `replace(text, with)` | `$1`, `$name`, `${name}` and `$$` in `with`, `limit` for the first few |
| `replace_by(text, with)` | what a function gives for each |
| `searcher()` | a `Searcher` for many searches one after another: `is_match!`, `find!`, `captures!`, and `find_all!`, which gives a list |

`regex.escape` writes a text so that a pattern matches it as it is.

A `Regex` does not change: what a search has to remember is its own. A pattern whose whole
automaton was made in advance needs nothing. One that has too many states, or comes from `parse`,
makes them while it searches, and keeps them in the iterator or the `Searcher` of the caller.

## Time

Finding takes a step per byte of the text, times the size of the pattern at the very worst.
`find_all` is linear as a whole, also where each match needs a long look ahead: `(?:A.*Z|A)` on
many `A`s reads the rest of the text once for all of them, not once for each. The groups of a match
take its length times the size of the pattern.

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
    pair.replace("a=1, b=2", "$$", limit = 1) == "$, b=2"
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

A wrong pattern that stands in the source stops the build. `regex.parse` gives the same words:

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
