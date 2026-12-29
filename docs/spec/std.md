# std

What comes with the compiler and is asked for with `use`. Every file has its tests in it. What reaches outside of a program has a page of its own: [system](system.md).

## std.strings
Adds functions to `str`:

| Function | Gives |
|---|---|
| `starts_with(with: &str)`, `ends_with(with: &str)`, `has(what: &str)` | `bool` |
| `find(what: &str, from: int)` | `Option(int)`, the first place from `from` on |
| `after(start: &str)` | `Option(str)`, what follows when it starts with that |
| `cut(at: &str)` | `Option((str, str))`, what stands before and behind the first one |
| `replace(what: &str, with: &str)` | `str` with every one of them replaced |
| `lines()` | `List(str)`, its lines without what ends them |
| `chars()` | `List(str)`, its characters; a byte that is not UTF-8 is one of its own |
| `lower()` | `str` with the letters from A to Z as small ones |
| `split(at: u8)` | `List(str)`, one more than there are marks |
| `trim()` | `str` without spaces, tabs and line ends around it |
| `repeat(times: int)` | `str` |
| `is_utf8()` | `bool`: a string can hold any bytes |
| `distance(other: &str)` | `int`, how many letters have to change |
| `nearest(of: &List(str))` | `Option(str)`, the one that was probably meant |

and `join(between: &str) -> str` to `List(str)`. `strings.int_in(src: &str, from: int, to: int)` is the number between two places, of the type that is expected.

## std.maps
```parts
use std.maps

ages := () -> maps.Map(str, int) {
    var out := maps.Map.new()
    out.set!("ann", 31)
    out
}
```

A key can be of any type that `==` compares, and so can an item of a `Set`. Going through one is in the order in which they came, except that the last takes the place of one that is removed.

| Function of `Map(K, V)` | Gives |
|---|---|
| `new()`, `len()` | an empty map; `int` |
| `has(key: &K)`, `get(key: &K)` | `bool`; `Option(&V)` |
| `set!(key: K, value: V)` | nothing |
| `remove!(key: &K)` | `Option(V)`, what stood there |
| `keys()`, `values()` | `&List(K)` and `&List(V)`, in the same order |
| `pairs()` | both together, in that order: `for (key, value) in ages.pairs()` |

`Set(T)` has `new()`, `len()`, `has(item)`, `items()`, `push!(item)`, `place!(item)`, which puts it there if it is new and says where it stands in `items()`, and `remove!(item)`, which says whether it was there.

## std.json
Reads JSON into the types of a program, and writes them. There is nothing to declare.

```parts
use std.json

Task := (id: int, title: str, tags: List(str) = [], due: Option(int))

done := (src: str) -> Result(str) {
    var tasks: List(Task) = json.parse(src)?
    _ = tasks.pop!()
    Ok(json.print(&tasks, indent = 2)?)
}
```

| Function | Gives |
|---|---|
| `parse(src: str, depth: int = 128)` | `Result(T, json.Error)`, where `T` is what is expected. `depth` is how far lists and objects may stand in each other |
| `print(value: &T, indent: int = 0)` | `Result(str, json.Unsaid)`, on one line without an indent. A NaN, an infinity and a string that is not UTF-8 are an error with the way to them, `[0].title: this string is not UTF-8` |

| Type | JSON |
|---|---|
| a record, a tuple with names | an object. Members come in any order, and one that is left out gets its default |
| a tuple without names, `List` | a list |
| `Option` | the value or `null`, and it can be left out. An `Option` in an `Option` is refused, since there is only one `null` |
| a variant without fields | its name, `"Up"` |
| a variant with fields | an object with one member: `{"Move": {"x": 1}}`, `{"Left": 3}` for one field without a name, `{"Both": [1, 2]}` for several |
| `maps.Map(str, V)` | an object |
| `json.Value` | anything: `Null`, `Bool`, `Number` with the digits as they are, `String`, `Array`, `Object` |

`@json.Key("user-id")` in front of a field or a variant is its name in JSON. A member that no field has is an error, as is one that is given twice. `@json.Ignored` in front of a type leaves the unknown ones out.

The error says the line, the column and the way through the value: `3:14: [0].title: expected a string, found a number`. A type with a function, an `any`, or fields that only its own file sees is refused while compiling.

## std.paths
| Function | Of `"a/b.sn"` |
|---|---|
| `dir(path)`, `name(path)` | `"a"`, `"b.sn"` |
| `ext(path)`, `without_ext(path)` | `"sn"`, `"a/b"` |
| `join(base, path)` | the path seen from the directory `base` |
| `normalize(path)` | the same path without `.`, `..` and empty parts |
| `is_absolute(path)`, `escapes(path)` | `bool`; whether a plain path leaves the directory it starts in |

All of them only look at the string of a path. `sys.fs` knows what is there.

## std.ansi
`Colors(on)` has `bold`, `faint`, `red`, `green`, `yellow`, `blue` and `cyan`, each `(text: str) -> str`. When it is off, the string stays as it is. `fitting(&sys.env, sys.stdout.is_tty(), when)` gives one for what somebody asks for with `when: ansi.When`: `Always`, `Never`, or `Auto`, the default, which is on when a person looks and off where `NO_COLOR` is set.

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
    for name in &config.names { for _ in 0..config.times { sys.stdout.print("hello {name}{ config.loud => "!", "" }\n") } }
}
```

| Function | Gives |
|---|---|
| `args(sys: &System)` | the value. For `--help` and `--version` it says so and ends the program with 0. A mistake ends it with 2 |
| `parse(words, name, paint, env, width)` | `Result(T, cli.Stop)`, for a test or a program that goes on. Only `words` is needed. `env` is a function from a name to an `Option(str)`, and `width` is where the help breaks its lines |
| `offers(&words, &none)` | what can stand as the last of the words, or `None` for a path. `none: Option(Tool) = None` says which type |
| `script(shell, program, asks)` | the lines that make a `Bash`, `Zsh`, `Fish` or `Nushell` complete a program. `asks` are the words of its command that prints the offers |

| Field | On the command line |
|---|---|
| `dry_run: bool` | `--dry-run`, and `--no-dry-run` when it is `True` by default |
| `out: str`, `jobs: u8` | `--out FILE`, `--out=FILE`. It is needed, unless it has a default or is an `Option` |
| `only: List(str)` | `--only a --only b` |
| `form: Form`, whose variants have no fields | `--form plain`, one of their names |
| a type that has `parse := (text: &str) -> Result(Self, str)` | one word, read by that function |

| Attribute | Does |
|---|---|
| `Help(text)` | what the help says of a field, a command or the program |
| `Short(letter)` | `-l` for `--loud`. `-lt 3` and `-lt3` work |
| `Name(name)`, `Value(name)` | another name, and what the help calls the value. The program itself is called what it was started as |
| `Arg`, `Rest` | the next word that is no option, and everything behind the last one, options too |
| `Flat` | the fields of this record are options here |
| `Command` | the field is a command. `Option(Tool)` can be left out |
| `Version(number)` | what `--version` shows |
| `Alias(name)` | a second name of a command |
| `Count` | how often it stands there: `-vv` is 2 |
| `Env(name)` | what the environment has under that name, when the option is not given. For a `bool`, `0`, `false`, `no` and nothing at all are `False` |
| `OneOf(word)` | of the options of a command with the same word only one can be given |
| `Group(title)` | the help lists it under that title |
| `Seen.Hidden` | it works, and nothing speaks of it |
| `More(text)`, `Examples([(line = "tool run", about = "start it")])` | what the help says above and below |

A type with several variants is a choice of commands, `Tool := Run(...) | NewFile(...)` for `run` and `new-file`. Commands can have commands, and an option of an outer one can stand anywhere behind it, so the help calls it global. `tool help run` is `tool run --help`. After `--` nothing is an option. A type that no word can stand for is refused while compiling, and so are two options with one name.

## std.sha256
`sha256.of(&bytes)` gives the `Digest` of a `List(u8)`: `"{digest}"` is its 64 hex digits, and `digest.bytes` an `Array(u8, 32)`. For what comes in pieces there is `Sum`, with `new()`, `push!(&bytes)` and `done()`, which gives the digest of all that came so far.

## std.package
What `package.sn` is written with: `package.Dir` and `package.Git`, see [packages](packages.md).
