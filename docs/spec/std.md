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

`List(str)` has `join(between: &str) -> str`, which puts `between` between the items. A `u8` gets `is_digit()`, `is_letter()` and `is_space()`, which know ASCII only, `is_in(of: &str)` for whether it is one of these bytes: `c.is_in("+-.eE")`, and `digit(base = 10)` for its value as a digit, an `Option(u8)`, up to base 36.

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

`Set(T)` has `new()`, `from(&items)`, `len()`, `has(item)`, `items()`, `push!(item)` (says whether it was new), `intern!(item)` (adds it if new and says where it stands in `items()`), and `remove!(item)` (says whether it was there). `union(&other)`, `intersection(&other)` and `difference(&other)` give a new one, and `is_subset(&other)` compares. Two maps, or two sets, are equal when they have the same in them, in whatever order it came. `extend!`, `retain!` and `clear!` are those of a map.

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
`Colors(on)` has `bold`, `dim`, `underline`, `red`, `green`, `yellow`, `blue`, `magenta` and `cyan`, each `(text: str) -> str`. When it is off, the string stays as it is. `detect(&sys.env, sys.stdout.is_tty(), when)` gives one for what somebody asks for with `when: ansi.When`: `Always`, `Never`, or `Auto`, the default, which is on when a person looks or `FORCE_COLOR` is set, and off where `NO_COLOR` is. `Status.new(&sys.stderr)` is a line at the bottom of a terminal: `draw!(text)` draws it again, `clear!()` takes it away before other lines are printed, and so does its end.

`paint(text, role)` gives what somebody reads the color of its `Role`: `Plain`, `Strong`, `Quiet`, `Name`, `Place`, `Good`, `Warning`, `Wrong`, `Heading`, `Amount`, a number with its unit, or `Prose`, with code in backticks. With `Colors(True, ansi.links(&sys.env, sys.stdout.is_tty(), sys.cwd()?))` a `Place` like `main.sn:3:9` can be clicked, and `ansi.link(text, url)` makes any text a link. Tables of these are in [std.layout](terminal.md#stdlayout).

`sanitize(&text)` is for text from somewhere else: every control character but the ends of lines and tabs becomes one mark, like `␛`, so a terminal shows it and obeys nothing in it. `strip(&text)` takes the escape sequences out, such as colors and links, and leaves the words.

## std.diff
`lines(&old, &new)` is a `List(Edit)` with the fewest lines to remove and add: `Same(line)`, `Removed(line)` and `Added(line)`. `print(&old, &new, colors, around = 3)` shows them behind `-` and `+`, with that many lines around each change and `...` for the rest.

## std.cli
Reads the command line into a type of the program. The options, the commands and the help are all made of that type.

```parts
use std.cli

@cli.Help("Greets people.")
Config := (
    @cli.Arg @cli.Help("who to greet")
    names: List(str)
    @cli.Short('l') @cli.Help("in capitals")
    loud: bool
    times: u8 = 1
)

main := (sys: System) {
    config: Config = cli.args(&sys)
    for name in &config.names { for _ in 0..config.times { sys.stdout.print("hello {name}{ config.loud => "!", "" }") } }
}
```

| Function | Gives |
|---|---|
| `args(sys: &System)` | the value. For `--help` and `--version` it says so and ends the program with 0. A mistake ends it with 2 |
| `parse(words, name, colors, env, width)` | `Result(T, cli.Stop)`, for a test or a program that goes on. Only `words` is needed. `env` is a function from a name to an `Option(str)`, and `width` is where the help breaks its lines |
| `complete(&words, &none)` | `Ok` with what can stand as the last of the words, or `Err` with the way to what is asked for, like `"run [PATH]"`. `none: Option(Tool) = None` says which type |
| `quoted(word)` | `str`, the word as somebody has to type it in a shell |
| `script(shell, program, asks)` | the lines that make a `Bash`, `Zsh`, `Fish` or `Nushell` complete a program. `asks` are the words of its command that prints the offers |

| Field | On the command line |
|---|---|
| `dry_run: bool` | `--dry-run`, and `--no-dry-run` when it is `True` by default |
| `out: str`, `jobs: u8` | `--out FILE`, `--out=FILE`. It is needed, unless it has a default or is an `Option` |
| `only: List(str)` | `--only a --only b` |
| `form: Form`, whose variants have no fields | `--form plain`, one of their names |
| a type that has `parse := (text: &str) -> Result(Self, str)` | one word, read by that function |
| `cli.Positive`, `cli.Duration` | such types: a whole number from 1 on in `value`, and a time above 0 in `nanoseconds`, as `90` (seconds), `500ms` or `1m30s` |

| Attribute | Does |
|---|---|
| `Help(text)` | what the help says of a field, a command or the program |
| `Short(letter)` | `-l` for `--loud`. `-lt 3` and `-lt3` work. With a digit, `-0` is this option and no longer a number |
| `Name(name)`, `Value(name)` | another name, and what the help calls the value. The program itself is called what it was started as |
| `Arg`, `Rest` | the next word that is no option, and everything behind the last one, options too |
| `Flat` | the fields of this record are options here |
| `Command` | the field is a command. `Option(Tool)` can be left out |
| `Version(number)` | what `--version` shows |
| `Alias(name)` | a second name of a command |
| `Count` | how often it stands there: `-vv` is 2 |
| `Env(name)` | what the environment has under that name, when the option is not given. A `bool` takes `1`, `true`, `yes`, `on` and `0`, `false`, `no`, `off` or nothing at all, and `Count` a number |
| `OneOf(word)` | of the options of a command with the same word only one can be given. One on the command line goes before one in the environment |
| `Group(title)` | the help lists it under that title |
| `Seen.Hidden` | it works, and nothing speaks of it |
| `More(text)`, `Examples([(line = "tool run", about = "start it")])` | what the help says above and below |

A type with several variants is a choice of commands, `Tool := Run(...) | NewFile(...)` for `run` and `new-file`. Commands can have commands, and an option of an outer one can stand anywhere behind it, so the help calls it global. `tool help run` is `tool run --help`. An option of the type `ansi.When` also decides whether the help and the mistakes have colors. After `--` nothing is an option. A type that no word can stand for is refused while compiling, and so are two options with one name.

## std.numbers
| Function | Gives |
|---|---|
| `min(a, b)`, `max(a, b)` | one of them, for every kind of number. As for [lanes](lanes.md): of floats, `b` where one is a NaN or both are a zero, so `max(x, 0.0)` drops a NaN in `x` and `max(0.0, x)` keeps it |
| `clamp(n, low, high)` | `n`, or the end that it is beyond. A NaN stays one, and a range with a NaN as an end panics |
| `abs(n)`, `pow(base, times: int)`, `gcd(a, b)` | an integer. What does not fit panics |
| `mul_wide(a: u64, b: u64)`, `swap_bytes(n)` | both words of a product, `(high, low)`, and the bytes of an integer the other way round |
| `count_ones(n)`, `leading_zeros(n)`, `trailing_zeros(n)`, `rotate_left(n, by: int)`, `rotate_right(n, by: int)` | bits of an integer. Zero has as many zeros as its type has bits |
| `add(a, b)`, `sub(a, b)`, `mul(a, b)` | `Option(T)`, None when it does not fit, for sizes that somebody else gives |
| `print(n, base: int)`, `parse(src: &str, base: int)` | `str` and `Option(T)` with the digits of a base from 2 to 36. In base 10 they are `n.str()` and `int.parse` |

## Pages of their own
[std.encoding.toml](toml.md), [std.encoding.csv](csv.md), [std.uuid](uuid.md), [std.version](version.md), [std.date.zones](time.md#stddatezones), and `std.acorn`, which `acorn.sn` is written with, in [packages](packages.md) and [format](format.md).
