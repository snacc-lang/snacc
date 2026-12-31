# Command lines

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
| `LastOf(word)` | of the options with the same word the last one given counts, also when it is one of them twice, as `-A1 -A2`. For programs that others call with options of their own in front |
| `Dashed` | the next word is the value, also if it begins with `-`: `-e -x`. Without it that is a mistake, since a value was probably forgotten, and `--name=-x` says it |
| `Group(title)` | the help lists it under that title |
| `Seen.Hidden` | it works, and nothing speaks of it |
| `More(text)`, `Examples([(line = "tool run", about = "start it")])` | what the help says above and below |

A type with several variants is a choice of commands, `Tool := Run(...) | NewFile(...)` for `run` and `new-file`. Commands can have commands, and an option of an outer one can stand anywhere behind it, so the help calls it global. `tool help run` is `tool run --help`. An option of the type `ansi.When` also decides whether the help and the mistakes have colors. After `--` nothing is an option. A type that no word can stand for is refused while compiling, and so are two options with one name.
