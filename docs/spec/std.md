# std

What comes with the compiler and is asked for with `use`. Every file has its tests in it. What reaches outside of a program has a page of its own: [system](system.md).

## std.strings
Adds functions to `str`:

| Function | Gives |
|---|---|
| `starts_with(with: &str)`, `ends_with(with: &str)`, `has(what: &str)` | `bool` |
| `find(what: &str, from: int)` | `Option(int)`, the first place from `from` on |
| `split(at: u8)` | `List(str)`, one more than there are marks |
| `trim()` | `str` without spaces, tabs and line ends around it |
| `repeat(times: int)` | `str` |
| `parse_int()` | `Option(int)` |
| `distance(other: &str)` | `int`, how many letters have to change |

and `join(between: &str) -> str` to `List(str)`.

## std.maps
```parts
use std.maps

ages := () -> maps.Map(str, int) {
    var out := maps.Map.new()
    _ = out.set!("ann", 31)
    out
}
```

A key can be of any type that `==` compares, and so can an item of a `Set`. Going through one is in the order in which they came, except that the last takes the place of one that is removed.

| Function of `Map(K, V)` | Gives |
|---|---|
| `new()`, `len()` | an empty map; `int` |
| `has(key: &K)`, `get(key: &K)` | `bool`; `Option(&V)` |
| `set!(key: K, value: V)` | `Option(V)`, what stood there before |
| `remove!(key: &K)` | `Option(V)`, what stood there |
| `keys()`, `values()` | `&List(K)` and `&List(V)`, in the same order |

`Set(T)` has `new()`, `len()`, `has(item)`, `items()`, and `push!(item)` and `remove!(item)`, which say whether that changed anything.

## std.json
Reads JSON into the types of a program, and writes them. There is nothing to declare.

```parts
use std.json

Task := (id: int, title: str, tags: List(str) = [], due: Option(int))

done := (src: str) -> Result(str) {
    var tasks: List(Task) = json.parse(src)?
    _ = tasks.pop!()
    Ok(json.print(&tasks, indent = 2))
}
```

| Function | Gives |
|---|---|
| `parse(src: str, depth: int = 128)` | `Result(T, json.Error)`, where `T` is what is expected. `depth` is how far lists and objects may stand in each other |
| `print(value: &T, indent: int = 0)` | `str`, on one line without an indent |

| Type | JSON |
|---|---|
| a record, a tuple with names | an object. Members come in any order, and one that is left out gets its default |
| a tuple without names, `List` | a list |
| `Option` | the value or `null`, and it can be left out |
| a variant without fields | its name, `"Up"` |
| a variant with fields | an object with one member, `{"Move": {"x": 1}}`, `{"Left": 3}` for one field without a name |
| `maps.Map(str, V)` | an object |
| `json.Value` | anything: `Null`, `Bool`, `Number` with the digits as they are, `String`, `Array`, `Object` |

`@json.Key("user-id")` in front of a field or a variant is its name in JSON. A member that no field has is an error, as is one that is given twice. `@json.Ignored` in front of a type leaves the unknown ones out.

The error says the line, the column and the way through the value: `3:14: tasks[0].title: expected a string, found a number`. A type with a function, an `any`, or fields that only its own file sees is refused while compiling.

## std.sort
Adds functions to `List(T)`. Items that are equal keep their order.

| Function | Needs | Gives |
|---|---|---|
| `sort!()`, `sorted()` | `T: Ord` | nothing; a sorted copy |
| `search(item: &T)` | `T: Ord`, a sorted list | `Ok(place)`, or `Err(place)` where it would go |
| `sort_by!(before: (&T, &T) -> bool)` | nothing | nothing |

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
`Colors(on)` has `bold`, `faint`, `red`, `green`, `yellow`, `blue` and `cyan`, each `(text: str) -> str`. When it is off, the string stays as it is. `fitting(&sys.env, sys.stdout.is_tty())` gives one that is on when a person looks, and off where `NO_COLOR` is set.

## std.cli
Reads what was written after the name of a program, by asking for it. The help is made from the questions:

```parts
use std.ansi
use std.cli

Ask := Greet(name: str, loud: bool) | Nothing

ask := (given: &var cli.Given) -> Ask {
    given.command!("greet", "say hello to somebody") => {
        given.letter!("l", "loud")
        loud := given.flag!("loud", "in capitals")
        Greet(given.needed!("NAME", "who to greet"), loud)
    }
    Nothing
}

main := (sys: System) -> int {
    var given := cli.Given.new("hi", "Greets people.", sys.args())
    asked := ask(&var given)
    given.done!(&ansi.fitting(&sys.env, sys.stdout.is_tty())) is {
        cli.Shown(text) => { sys.stdout.print(text), 0 }
        cli.Wrong(text) => { sys.stderr.print(text), 2 }
        cli.Ready => { sys.stdout.print("{asked is Greet(name, _) => "hello {name}\n", ""}"), 0 }
    }
}
```

| Function of `Given` | Gives |
|---|---|
| `command!(name, about)` | `bool`, whether this one comes next |
| `flag!(name, about)` | `bool`, for `--name` |
| `option!(name, value, about)` | `Option(str)`, for `--name VALUE` and `--name:=VALUE` |
| `letter!(letter, option)` | nothing: `-l` stands for `--loud` from here on |
| `needed!(name, about)` | `str`, the next word that is no option |
| `optional!(name, about)` | `Option(str)`, the same when it can be left out |
| `rest!(name, about)` | `List(str)`, everything behind the last argument, as it is |
| `wrong!(what)` | nothing: keeps one more mistake |
| `done!(paint)` | `Ready`, `Shown(text)` for help, or `Wrong(text)` with every mistake |

Options are asked for before arguments, since only then it is known which words belong to them. After `--` nothing is an option.
