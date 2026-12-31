# std.strings

Adds functions to `str`. A place and a length are counted in bytes, except where it says characters.

| Function | Gives |
|---|---|
| `starts_with(with: &str, at: int = 0)`, `ends_with(with: &str)`, `has(what: &str)` | `bool`. `at` is another place than the start |
| `find(what: &str, from: int = 0)`, `find_last(what: &str)` | `Option(int)`, the first place from `from` on, and the last. `from` outside of the string panics |
| `count(what: &str)` | `int`, how often it stands there, none of them in another |
| `strip_prefix(start: &str)`, `strip_suffix(end: &str)` | `Option(str)`, the rest when it starts, or ends, with that |
| `cut(at: &str)`, `cut_last(at: &str)` | `Option((str, str))`, what stands before and behind the first one, or the last |
| `replace(what: &str, with: &str)` | `str` with every one of them replaced |
| `split(between: &str)` | `List(str)`, one more than there are of `between` |
| `words()`, `lines()` | `List(str)`, what stands between blanks, and between line ends |
| `char(at: int)` | `Option(str)`, the character that starts there |
| `rune(at: int)`, `str.from_rune(code: int)` | `Option(int)`, the number of the character that starts there; `Option(str)`, the character with that number |
| `chars()`, `count_chars()` | `List(str)`, its characters, and how many; a byte that is not UTF-8 is one of its own |
| `lower()`, `upper()` | `str` with the letters from A to Z as small ones, or large ones |
| `trim()`, `trim_start()`, `trim_end()` | `str` without spaces, tabs and line ends around it, or on one side. `trim("-")` takes these bytes instead |
| `find_by(fits: (u8) -> bool, from: int = 0)` | `Option(int)`, where the first byte that fits stands |
| `pad_start(width: int, with: str = " ")`, `pad_end(width, with)` | `str` that is at least so many characters wide. A longer `with` is cut where it is wide enough, and an empty one panics when there is something to fill |
| `repeat(times: int)` | `str`, an empty one for 0 or less |
| `is_utf8()` | `bool`: a string can hold any bytes |
| `distance(other: &str)` | `int`, how many characters have to change |
| `nearest(of: &List(str))` | `Option(str)`, the one that was probably meant: at most one character in three differs, and the first of several that are as close |

`List(str)` has `join(between: &str) -> str`, which puts `between` between the items. A `u8` gets `is_digit()`, `is_letter()` and `is_space()`, which know ASCII only, `is_in(of: &str)` for whether it is one of these bytes: `c.is_in("+-.eE")`, and `digit(base = 10)` for its value as a digit, an `Option(u8)`, up to base 36. A `List(u8)` has `push_rune!(code: int)`, which adds the UTF-8 of a character, or gives `False` for a number that is none.

## Example

```test
use std.strings

// A method whose list a `for` does not need.
Words := (text: str)
Words {
    @Steps(counted)
    pub all := (&self) -> List(str) { self.text.words() }
}
counted := (words: &Words) -> Count { Count(words.text.words()) }
Count := (all: List(str), at: int = 0)
Count {
    pub next! := (&mut self) -> Option(str) {
        self.at == self.all.len() => None
        self.at += 1
        Some(self.all[self.at - 1])
    }
}

test "one after the other" {
    mut seen: List(str) = []
    for word in Words("a b").all() { seen.push!(word) }
    seen == Words("a b").all()
}
test "search" {
    "main.sn".starts_with("main")
    "main.sn".starts_with("sn", at = 5)
    "main.sn".ends_with(".sn")
    "main.sn".has("in")
    "banana".find("an") == Some(1)
    "banana".find("an", from = 2) == Some(3)
    "banana".find_last("an") == Some(3)
    "banana".count("an") == 2
    "key=1".find_by((c) { c.is_digit() }) == Some(4)
}
test "take apart" {
    "v1.2".strip_prefix("v") == Some("1.2")
    "v1.2".strip_suffix(".sn") == None
    "key=a=b".cut("=") == Some(("key", "a=b"))
    "key=a=b".cut_last("=") == Some(("key=a", "b"))
    "a,,b".split(",") == ["a", "", "b"]
    " two  words ".words() == ["two", "words"]
    "one\r\ntwo\n".lines() == ["one", "two"]
}
test "put together" {
    ["a", "b"].join(", ") == "a, b"
    "a-b".replace("-", "+") == "a+b"
    "ab".repeat(3) == "ababab"
}
test "layout" {
    "  a ".trim() == "a"
    "  a ".trim_start() == "a "
    "  a ".trim_end() == "  a"
    "--a-".trim("-") == "a"
    "1.500".trim_end("0") == "1.5"
    "7".pad_start(3, "0") == "007"
    "ab".pad_end(4) == "ab  "
    "Ab".lower() == "ab"
    "Ab".upper() == "AB"
}
test "characters" {
    "h\xC3\xA9".len() == 3
    "h\xC3\xA9".count_chars() == 2
    "h\xC3\xA9".chars() == ["h", "\xC3\xA9"]
    "h\xC3\xA9".char(1) == Some("\xC3\xA9")
    "h\xC3\xA9".rune(1) == Some(0xE9)
    str.from_rune(0xE9) == Some("\xC3\xA9")
    not "\xFF".is_utf8()
}
test "bytes" {
    '7'.is_digit() and 'x'.is_letter() and ' '.is_space()
    'F'.digit(16) == Some(15)
    '+'.is_in("+-")
}
test "a character for bytes" {
    mut out := ['h']
    out.push_rune!(0xE9) and not out.push_rune!(0xD800)
    str.from(&out) == "h\xC3\xA9"
}
test "bytes as lanes" {
    block: Simd(u8, 16) = "a line of sixteen".lanes(0)
    block.eq(Simd.splat(' ')).first() == Some(1)
}
test "lanes of another width" {
    word: Simd(u32, 4) = Simd.splat(0x04030201)
    bytes: Simd(u8, 16) = word.bits()
    bytes.lanes[0] == 1 and bytes.lanes[3] == 4 and bytes.lanes[4] == 1
}
test "typing mistakes" {
    "lenght".distance("length") == 1
    "lenght".nearest(&["width", "length"]) == Some("length")
}
```
