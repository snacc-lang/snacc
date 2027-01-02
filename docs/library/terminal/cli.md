# std.cli

Read the command line into a type of your program. The options, commands and help all come from that type.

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

`cli.args(&sys)` reads the command line of the program: `--help` and `--version` print and exit with 0, a mistake exits with 2. `cli.parse` does the same for given words and returns, and `complete`, `script` and `quoted` are for completion. `snacc doc cli` lists all of it, with what each does.

## Fields

| Field | On the command line |
|---|---|
| `dry_run: bool` | `--dry-run`, and `--no-dry-run` when it is `True` by default |
| `out: str`, `jobs: u8` | `--out FILE`, `--out=FILE`. Required unless it has a default or is an `Option` |
| `only: List(str)` | `--only a --only b` |
| `define: List((name: str, value: str))` | `--define NAME VALUE`: a tuple takes one word per part. Also `Option((int, int))` |
| `form: Form`, whose variants have no fields | `--form plain`, one of their names |
| a type with a `parse(text)` of its own | one word, read by that function |
| `cli.Positive` | a whole number from 1 on, in `value` |
| `cli.Duration` | a time above 0 in `nanoseconds`, as `90` (seconds), `500ms` or `1m30s` |
| `cli.Size` | `bytes`, as `512`, `10M`, `2GiB`. `K`, `M`, `G`, `T` are powers of 1000 and `Ki`, `Mi`, `Gi`, `Ti` of 1024, with a `B` behind them or none |

`parse` gives `Option(Self)`, as for numbers, `date.Date` and `net.ip.Network`, or `Result(Self, str)` to say why a word is none. `uuid.Uuid` and `version.Version` say where it is wrong.

The help names a value `NUMBER`, `TIME` or `SIZE` for the last three types, also inside `Option` and `List`. Otherwise it uses the field name, and for a tuple the names of its parts.

## Attributes

An attribute is written as `@cli.Help("..")` before what it is about:

- `Help`, `Name`, `Value`, `Group`, `Seen.Hidden`, `More` and `Examples` are about what the help says.
- `Short`, `Alias`, `Env`, `Delimiter`, `Dashed` and `Count` are about how a value is given.
- `Arg`, `Rest`, `Flat` and `Command` are about where a field is filled from, and `Version(number)` is what `--version` shows.
- `Requires(name)`, `OneOf(word)` and `LastOf(word)` are about which options go together.

The program is called by the name it was started with.

## Commands

A type with several variants is a choice of commands: `Tool := Run(...) | NewFile(...)` gives `run` and `new-file`.

- Commands can have commands. An option of an outer command can go anywhere after it, so the help calls it global.
- `tool help run` is `tool run --help`.
- A command typed without its parent gets a hint: ``error: `add` is in `package`: snacc package add x``.
- An option of type `ansi.When` also sets the colors of help and mistakes.
- After `--` nothing is an option.
- A type that no word can stand for is a compile error, and so are two options with one name.

## Aliases

`@cli.Alias(["ls", "l"])` gives a command two more names. On an option, a longer name is another long option and a single letter is one more short letter, which needs a `Short` beside it: `@cli.Short('c') @cli.Alias(["colour", "C"])` takes `--colour` and `-C`. A `bool` that is `True` by default takes `--no-colour`. On a variant it is another word for the value, as `--format yml` for `yaml`.

| Given as | Works | Help and completion | On stderr |
|---|---|---|---|
| `names` | yes | named | |
| `hidden = [..]` | yes | not | |
| `deprecated = [..]` | yes | not | `note: rm is deprecated, use remove` |

The help says `(also ls, l)`. Completion offers each name once, plus an alias once you start to type it. A typo close to a shown alias suggests it: `unknown command lss, did you mean ls, for list?`.

An alias that clashes with another name, alias or letter of the same command, or with `help`, or with `version` where there is `--version`, is a compile error naming both.

`cli.notes(words, &none, env, settings, aliases)` returns what would be printed on stderr, without a `System`.

### Aliases of a user

`cli.args(&sys, aliases = Some(cli.Aliases.new(..)))` lets your users name their own commands, as `l` for `["log", "--limit", "5"]`. `parse` and `complete` take the same argument.

| `cli.Aliases.new` | Takes the aliases from |
|---|---|
| `own = [cli.Expansion("l", ["log"])]` | a list in your program |
| `file = True` | the table `aliases` of the [settings](settings.md). It wins over `own` for the same name |

- A name is expanded where the first command goes, also after options and `help`. Its words can start with options and with another alias.
- A command's name and aliases win over a user's alias, and a note says so.
- A loop is refused: `alias loop: a, then b, then a`.
- The help lists them under `Aliases`, and completion offers them.
- A program that does not pass `aliases` contains no code for them.

## Completion

Every program that calls `args` completes in Bash, Zsh, fish and Nushell (0.108 or later). With `COMPLETE` set to a shell name it prints the script for it, and the script asks the program what fits:

```sh
source <(COMPLETE=bash tool)
COMPLETE=zsh tool > ~/.zfunc/_tool
COMPLETE=fish tool > ~/.config/fish/completions/tool.fish
COMPLETE=nushell tool | save tool.nu
```

It offers commands, options and variant names, and files for other values. To offer more, such as names from a file, call `complete` and `script` yourself.

## Example

Tests for commands, custom types, aliases and completion are in [examples/cli.md](examples/cli.md).
