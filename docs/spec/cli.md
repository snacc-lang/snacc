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
| `parse(words, name, colors, env, width)` | `Result(T, cli.Stop)`, for a test or a program that goes on. Only `words` is needed. `env` is a function from a name to an `Option(str)`, and `width` is that of the terminal: help breaks its lines there, and a mistake cuts a long command line around its word |
| `complete(&words, &none)` | `Ok` with what can stand as the last of the words, or `Err` with the way to what is asked for, like `"run [PATH]"`. `none: Option(Tool) = None` says which type |
| `quoted(word)` | `str`, the word as somebody has to type it in a shell |
| `script(shell, program, asks)` | the lines that make a `Bash`, `Zsh`, `Fish` or `Nushell` complete a program. `asks` are the words of its command that prints the offers |

| Field | On the command line |
|---|---|
| `dry_run: bool` | `--dry-run`, and `--no-dry-run` when it is `True` by default |
| `out: str`, `jobs: u8` | `--out FILE`, `--out=FILE`. It is needed, unless it has a default or is an `Option` |
| `only: List(str)` | `--only a --only b` |
| `define: List((name: str, value: str))` | `--define NAME VALUE`: a tuple takes a word for each of its parts, and the help names them after the parts. Also `Option((int, int))` |
| `form: Form`, whose variants have no fields | `--form plain`, one of their names |
| a type that has `parse := (text: &str) -> Result(Self, str)` | one word, read by that function |
| `cli.Positive`, `cli.Duration` | such types: a whole number from 1 on in `value`, and a time above 0 in `nanoseconds`, as `90` (seconds), `500ms` or `1m30s` |
| `cli.Size` | one more, in `bytes`: `512`, `10M`, `2GiB`. `K`, `M`, `G` and `T` are powers of 1024, `kB`, `MB`, `GB` and `TB` of 1000 |

The help calls the value `NUMBER`, `TIME` or `SIZE` for these, also behind `Option` and `List`, and by the name of the field for the rest.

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
| `Delimiter(text)` | one word holds several values of a `List`: `--only a,b` |
| `Requires(name)` | the option of this name has to be given too |
| `OneOf(word)` | of the options of a command with the same word only one can be given. One on the command line goes before one in the environment |
| `LastOf(word)` | of the options with the same word the last one given counts, also when it is one of them twice, as `-A1 -A2`. For programs that others call with options of their own in front |
| `Dashed` | the next word is the value, also if it begins with `-`: `-e -x`. Without it that is a mistake, since a value was probably forgotten, and `--name=-x` says it |
| `Group(title)` | the help lists it under that title |
| `Seen.Hidden` | it works, and nothing speaks of it |
| `More(text)`, `Examples([(line = "tool run", about = "start it")])` | what the help says above and below |

A type with several variants is a choice of commands, `Tool := Run(...) | NewFile(...)` for `run` and `new-file`. Commands can have commands, and an option of an outer one can stand anywhere behind it, so the help calls it global. `tool help run` is `tool run --help`. A command that is typed without the one around it says where it stands, as ``error: `add` is in `package`: snacc package add x``. An option of the type `ansi.When` also decides whether the help and the mistakes have colors. After `--` nothing is an option. A type that no word can stand for is refused while compiling, and so are two options with one name.

## Completion
Every program that calls `args` completes in Bash, Zsh, fish and Nushell (0.108 or later). With `COMPLETE` set to the name of a shell it prints the script for it, and the script asks the program what fits:

```sh
source <(COMPLETE=bash tool)
COMPLETE=zsh tool > ~/.zfunc/_tool
COMPLETE=fish tool > ~/.config/fish/completions/tool.fish
COMPLETE=nushell tool | save tool.nu
```

Offered are commands, options and the names of the variants. For other values the shell offers files. A program that has more to offer, such as names out of a file, calls `complete` and `script` itself.

## Settings from a file

`cli.args(&sys, settings = settings.load(&sys, "server.toml"))`, with `use std.cli.settings`, fills what neither the command line nor the environment gives from a TOML file. The order is: command line, environment, file, default.

A key is the long name of an option (`dry-run` for the field `dry_run`, `no-color` for a `bool` that is on by default), and the options of a command stand in a table of its name. A list option takes an array, or one text that its delimiter splits. Arguments that are given by their place cannot be set in a file.

An error about a value names where it is from: `port in server.toml:1:8`, or `PORT in the environment`. A key that no option has is an error, and so is a file that is no TOML. A file that is not there gives nothing; one that cannot be read ends the program.

Only a program that uses `std.cli.settings` carries the reader of TOML. Another format is a module of its own that gives a `List(cli.Setting)`; `cli.parse` takes the same list.
