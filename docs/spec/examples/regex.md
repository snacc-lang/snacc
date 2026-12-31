# std.regex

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
