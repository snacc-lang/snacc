# std

What comes with the compiler and is asked for with `use`. Every file has its tests in it. What reaches outside of a program has a page of its own: [system](system.md). So has work on all cores: [concurrency](concurrency.md).

## std.strings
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

## std.bytes
Searches a `List(u8)` as `std.strings` does a `str`: `bytes.find(&list, "\n")`. The last two arguments, `from` and `to`, ask only for what stands in that part. `from` outside of the list panics, and `to` stops at its end.

| Function | Gives |
|---|---|
| `find(src, what: &str)`, `find_last(src, what: &str)` | `Option(int)`, the first place in the list, and the last |
| `count(src, what: &str)` | `int`, how often it stands there, none of them in another |

One byte takes a step for 64 places, more take two rare bytes at 16 places each. No text makes it slow.

## std.regex, std.unicode
Regular expressions with the syntax of RE2 and of the Rust crate `regex`, in linear time, and the categories, scripts and case folding of Unicode: [regex](regex.md).

## std.maps
```parts
use std.maps

ages := () -> maps.Map(str, int) {
    mut out := maps.Map.new()
    out.set!("ann", 31)
    out
}
```

A key can be of any type that `==` compares, and so can an item of a `Set`. Going through one is in the order in which they came, except that the last takes the place of one that is removed.

| Function of `Map(K, V)` | Gives |
|---|---|
| `new()`, `from(pairs: &List((K, V)))`, `len()` | an empty map; one with these; `int` |
| `has(key: &K)`, `get(key: &K)` | `bool`; `Option(&V)` |
| `set!(key: K, value: V)`, `extend!(other: &Map(K, V))` | nothing. The later value counts |
| `entry!(key: K, start: V)` | `&mut V`, the value where it stands. A key that is not there gets `start` first: `counts.entry!(word, 0) += 1` |
| `remove!(key: &K)` | `Option(V)`, what stood there |
| `retain!(fits: (&K, &V) -> bool)`, `clear!()` | nothing. Drops what does not fit, or everything |
| `map(to: (&K, &V) -> W)` | `Map(K, W)` with the same keys |
| `keys()`, `values()` | `&List(K)` and `&List(V)`, in the same order |
| `pairs()` | both together, in that order: `for (key, value) in ages.pairs()` |
| `entries()` | `List((K, V))`, copies of both, in the order they came. With `use std.sort`, `counts.entries().sorted_on((one) { (word, n) := one, (-n, word) })` sorts by count, then by word |

`Set(T)` has `new()`, `from(&items)`, `len()`, `has(item)`, `items()`, `push!(item)` (says whether it was new), `intern!(item)` (adds it if new and says where it stands in `items()`), and `remove!(item)` (says whether it was there). `union(&other)`, `intersection(&other)` and `difference(&other)` give a new one, `symmetric_difference(&other)` has what only one of them has, and `is_subset(&other)` and `is_disjoint(&other)` compare. Two maps, or two sets, are equal when they have the same in them, in whatever order it came. `extend!`, `retain!` and `clear!` are those of a map.

`maps.group(&items, key)` gives a `Map(K, List(T))`: the items under what `key` gives for each.

## std.paths
| Function | Of `"a/b.sn"` |
|---|---|
| `dir(path)`, `name(path)` | `"a"`, `"b.sn"` |
| `ext(path)`, `stem(path)` | `"sn"`, `"b"` |
| `without_ext(path)`, `with_ext(path, "c")` | `"a/b"`, `"a/b.c"`. What names no file, like `"a/"` and `".."`, stays. A separator in the new extension panics |
| `parts(path)` | `["a", "b.sn"]`. An absolute one starts with `"/"` |
| `join(base, path)` | the path seen from the directory `base` |
| `relative(from, to)` | `Option(str)`, the way from a directory to a path: `"../c"` from `"a/b"` to `"a/c"` |
| `normalize(path)` | the same path without `.`, `..` and empty parts |
| `is_absolute(path)`, `escapes(path)` | `bool`; whether it begins at a root, and whether it leaves the directory it starts in |

On Windows a drive alone, as in `C:a`, is a prefix and no root: `name` gives `a`, `join("C:", "f")` is `C:f`, and it is not absolute, although it `escapes`. All of them only look at the string of a path. `sys.fs` knows what is there. Patterns over paths and the rules of `.gitignore`: [std.paths.glob and std.paths.ignore](globs.md).

## std.ansi
`Colors(on)` has `bold`, `dim`, `underline`, `reverse`, `red`, `green`, `yellow`, `blue`, `magenta` and `cyan`, each `(text: str) -> str`. When it is off, the string stays as it is. `detect(&sys.env, sys.stdout.is_tty(), when)` gives one for what somebody asks for with `when: ansi.When`: `Always`, `Never`, or `Auto`, the default, which is on when a person looks or `FORCE_COLOR` is set, and off where `NO_COLOR` is. It sets `ascii` where `LC_ALL`, `LC_CTYPE` or `LANG` names no UTF-8, and `sign("✓", "ok")` then gives the second. `Status.new(&sys.stderr)` is a line at the bottom of a terminal: `draw!(text)` draws it again, `clear!()` takes it away before other lines are printed, and so does its end.

`paint(text, role)` gives what somebody reads the color of its `Role`: `Plain`, `Strong`, `Quiet`, `Name`, `Place`, `Good`, `Warning`, `Wrong`, `Heading`, `Amount`, a number with its unit, or `Prose`, with code in backticks. With `Colors(True, ansi.links(&sys.env, sys.stdout.is_tty(), sys.cwd()?))` a `Place` like `main.sn:3:9` can be clicked, and `ansi.link(text, url)` makes any text a link. Tables of these are in [std.layout](terminal.md#stdlayout).

`sanitize(&text)` is for text from somewhere else: every control character but the ends of lines and tabs becomes one mark, like `␛`, so a terminal shows it and obeys nothing in it. With `one_line = True` the ends of lines and tabs become marks too, as in the name of a file, which can have both. `strip(&text)` takes the escape sequences out, such as colors and links, and leaves the words.

## std.diff
`lines(&old, &new)` is a `List(Edit)` with the fewest lines to remove and add: `Same(line)`, `Removed(line)` and `Added(line)`. `print(&old, &new, colors, around = 3)` shows them behind `-` and `+`, with that many lines around each change and `...` for the rest.

In bytes that a program writes itself, `begin(&mut out, &style)` starts a style and `reset(&mut out)` ends it, both nothing when the colors are off. An `ansi.Style` has a `color`, an `Option(ansi.Color)`, and `bold`, `dim`, `underline` and `reverse`, and takes the place of the one before it.

## std.cli
A command line read into a type, with the help and the completion of shells made from it: [cli](cli.md).

## std.numbers
| Function | Gives |
|---|---|
| `min(a, b)`, `max(a, b)` | one of them, for every kind of number. As for [lanes](lanes.md): of floats, `b` where one is a NaN or both are a zero, so `max(x, 0.0)` drops a NaN in `x` and `max(0.0, x)` keeps it |
| `clamp(n, low, high)` | `n`, or the end that it is beyond. A NaN stays one, and a range with a NaN as an end panics |
| `abs(n)`, `pow(base, times: int)`, `gcd(a, b)` | an integer. What does not fit panics |
| `div_ceil(a, by)`, `round_up(n, of)` | `a / by` rounded up, and the first multiple of `of` that is not below `n`, for numbers from 0 on |
| `mul_wide(a: u64, b: u64)`, `swap_bytes(n)` | both words of a product, `(high, low)`, and the bytes of an integer the other way round |
| `count_ones(n)`, `leading_zeros(n)`, `trailing_zeros(n)`, `rotate_left(n, by: int)`, `rotate_right(n, by: int)` | bits of an integer. Zero has as many zeros as its type has bits |
| `add(a, b)`, `sub(a, b)`, `mul(a, b)` | `Option(T)`, None when it does not fit, for sizes that somebody else gives |
| `print(n, base: int)`, `parse(src: &str, base: int)` | `str` and `Option(T)` with the digits of a base from 2 to 36. In base 10 they are `n.str()` and `int.parse` |

## Pages of their own
[std.encoding.toml](toml.md), [std.encoding.csv](csv.md), [std.uuid](uuid.md), [std.version](version.md), [std.date.zones](time.md#stddatezones), [std.heap, deque, btree, bitset and lru](collections.md), [std.stats](stats.md), [std.archive](archive.md), [std.net.ip](ip.md), [std.encoding.dotenv](dotenv.md), [std.big](big.md), and `std.package`, which `package.sn` is written with, in [packages](packages.md) and [format](format.md).
