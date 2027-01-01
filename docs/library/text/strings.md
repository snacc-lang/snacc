# std.strings

`use std.strings` adds searching, splitting, trimming and joining to `str`. Positions and lengths count bytes unless the table says characters.

## Functions on a string

A `View(str)` is a [piece of the string](../../language/views.md): nothing is copied, and the string can't change while the piece is used. `.copy()` makes a `str` of one, and `strs()` of a list of them.

| Function | Gives |
|---|---|
| `starts_with(with: &str, at: int = 0)`, `ends_with(with: &str)`, `has(what: &str)` | `bool`. `at` checks from that position instead of the start |
| `find(what: &str, from: int = 0)`, `find_last(what: &str)` | `Option(int)`, the first position from `from` on, and the last. `from` outside the string panics |
| `find_by(fits: (u8) -> bool, from: int = 0)` | `Option(int)`, the position of the first byte that fits |
| `count(what: &str)` | `int`, how often it occurs, without overlaps |
| `strip_prefix(start: &str)`, `strip_suffix(end: &str)` | `Option(View(str))`, the rest, if the string starts or ends with that |
| `cut(at: &str)`, `cut_last(at: &str)` | `Option((View(str), View(str)))`, the parts before and after the first or last occurrence |
| `split(between: &str)` | `List(View(str))`, one more piece than there are separators |
| `words()`, `lines()` | `List(View(str))`, split at whitespace, or at line ends |
| `trim()`, `trim_start()`, `trim_end()` | `View(str)` without spaces, tabs and line ends on both sides or one. `trim("-")` removes these bytes instead |
| `replace(what: &str, with: &str)` | `str` with every occurrence replaced |
| `pad_start(width: int, with: str = " ")`, `pad_end(width, with)` | `str` at least `width` characters wide. A longer `with` is cut to fit, and an empty one panics if there is something to fill |
| `repeat(times: int)` | `str`, empty for 0 or less |
| `lower()`, `upper()` | `str` with A to Z lowercased or uppercased |
| `char(at: int)` | `Option(View(str))`, the character that starts there |
| `rune(at: int)`, `str.from_rune(code: int)` | `Option(int)`, the code point of the character there; `Option(str)`, the character with that code point |
| `chars()`, `count_chars()` | `List(View(str))` of the characters, and their number. A byte that is not UTF-8 counts as one |
| `is_utf8()` | `bool`. A string can hold any bytes |
| `snake()`, `camel()` | `str`, a name as `my_var`, or as `myVar`. `camel` keeps the first letter |
| `distance(other: &str)` | `int`, how many characters are added, removed, changed or swapped with the next |
| `nearest(of: &List(str))` | `Option(str)`, the one that was probably meant: case aside, at most one character in three differs, and never more than three. Of equally close ones you get the first |

## Lists and bytes

- `List(str)` has `join(between: &str) -> str`.
- A `u8` has `is_digit()`, `is_letter()` and `is_space()`, which know ASCII only.
- `c.is_in("+-.eE")` says whether a byte is one of these.
- `c.digit(base = 10)` is its value as a digit, an `Option(u8)`, up to base 36.
- A `List(u8)` has `push_rune(code: int)`, which appends the UTF-8 of a code point, or returns `False` if the number is not a character.

## Example

```test
use std.strings

// A method whose list a `for` does not need.
Words := (text: str)
Words {
    @Steps(counted)
    pub all := (&self) -> List(str) { self.text.words().strs() }
}
counted := (words: &Words) -> Count { Count(words.text.words().strs()) }
Count := (all: List(str), at: int = 0)
Count {
    pub next := (&mut self) -> Option(str) {
        self.at == self.all.len() => None
        self.at += 1
        Some(self.all[self.at - 1])
    }
}

test "one after the other" {
    mut seen: List(str) = []
    for word in Words("a b").all() { seen.push(word) }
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
    out.push_rune(0xE9) and not out.push_rune(0xD800)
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
test "names" { "HTTPServer".snake() == "http_server" and "my_var".camel() == "myVar" }
test "typing mistakes" {
    "lenght".distance("length") == 1
    "lenght".nearest(&["width", "length"]) == Some("length")
}
```
