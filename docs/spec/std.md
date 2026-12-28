# std

What comes with the compiler and is asked for with `use`. Every file has its tests in it.

## std.texts
Adds functions to `Text`:

| Function | Gives |
|---|---|
| `starts(with: &Text)`, `ends(with: &Text)`, `has(what: &Text)` | `Bool` |
| `position(what: &Text, from: Int)` | `Option(Int)`, the first place from `from` on |
| `split(at: Byte)` | `List(Text)`, one more than there are marks |
| `trimmed()` | `Text` without spaces, tabs and line ends around it |
| `repeated(times: Int)` | `Text` |
| `number()` | `Option(Int)` |
| `distance(other: &Text)` | `Int`, how many letters have to change |

and `joined(between: &Text) -> Text` to `List(Text)`.

## std.maps
```parts
use std.maps

ages = () -> maps.Map(Text, Int) {
    var out = maps.Map.new()
    _ = out.set!("ann", 31)
    out
}
```

A key can be of any type that `==` compares, and so can an item of a `Set`. Going through one is in the order in which they came, except that the last takes the place of one that is removed.

| Function of `Map(K, V)` | Gives |
|---|---|
| `new()`, `size()` | an empty map; `Int` |
| `has(key: &K)`, `get(key: &K)` | `Bool`; `Option(&V)` |
| `set!(key: K, value: V)` | `Option(V)`, what stood there before |
| `remove!(key: &K)` | `Option(V)`, what stood there |
| `keys()`, `values()` | `&List(K)` and `&List(V)`, in the same order |

`Set(T)` has `new()`, `size()`, `has(item)`, `items()`, and `push!(item)` and `remove!(item)`, which say whether that changed anything.

## std.sorting
Adds functions to `List(T)`. Items that are equal keep their order.

| Function | Needs | Gives |
|---|---|---|
| `sort!()`, `sorted()` | `T: Ordered` | nothing; a sorted copy |
| `search(item: &T)` | `T: Ordered`, a sorted list | `Ok(place)`, or `Err(place)` where it would go |
| `sort_by!(before: (&T, &T) -> Bool)` | nothing | nothing |

## std.paths
| Function | Of `"a/b.sn"` |
|---|---|
| `folder(path)`, `name(path)` | `"a"`, `"b.sn"` |
| `ending(path)`, `without_ending(path)` | `"sn"`, `"a/b"` |
| `inside(base, path)` | the path seen from the folder `base` |
| `plain(path)` | the same path without `.`, `..` and empty parts |
| `is_absolute(path)`, `leaves(path)` | `Bool`; whether a plain path leaves the folder it starts in |

All of them only look at the text of a path. `system.files` knows what is there.

## std.colors
`Colors(on)` has `bold`, `faint`, `red`, `green`, `yellow`, `blue` and `cyan`, each `(text: Text) -> Text`. When it is off, the text stays as it is. `fitting(&system, system.out.is_terminal())` gives one that is on when a person looks, and off where `NO_COLOR` is set.

## std.commands
Reads what was written after the name of a program, by asking for it. The help is made from the questions:

```parts
use std.colors
use std.commands

Ask = Greet(name: Text, loud: Bool) | Nothing

ask! = (given: &var commands.Given) -> Ask {
    given.command!("greet", "say hello to somebody") => {
        given.letter!("l", "loud")
        loud = given.flag!("loud", "in capitals")
        Greet(given.needed!("NAME", "who to greet"), loud)
    }
    Nothing
}

main = (system: System) -> Int {
    var given = commands.Given.new("hi", "Greets people.", system.arguments())
    asked = ask!(&var given)
    given.done!(&colors.fitting(&system, system.out.is_terminal())) is {
        commands.Shown(text) => { system.out.print(text), 0 }
        commands.Wrong(text) => { system.error.print(text), 2 }
        commands.Ready => { system.out.print("{asked is Greet(name, _) => "hello {name}\n", ""}"), 0 }
    }
}
```

| Function of `Given` | Gives |
|---|---|
| `command!(name, about)` | `Bool`, whether this one comes next |
| `flag!(name, about)` | `Bool`, for `--name` |
| `option!(name, value, about)` | `Option(Text)`, for `--name VALUE` and `--name=VALUE` |
| `letter!(letter, option)` | nothing: `-l` stands for `--loud` from here on |
| `needed!(name, about)` | `Text`, the next word that is no option |
| `optional!(name, about)` | `Option(Text)`, the same when it can be left out |
| `rest!(name, about)` | `List(Text)`, everything behind the last argument, as it is |
| `wrong!(what)` | nothing: keeps one more mistake |
| `done!(paint)` | `Ready`, `Shown(text)` for help, or `Wrong(text)` with every mistake |

Options are asked for before arguments, since only then it is known which words belong to them. After `--` nothing is an option.
