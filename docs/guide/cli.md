# Command line, environment and processes

## Options and subcommands
`std.cli` reads the command line into your own type. A variant is a choice of commands, a field with `@cli.Arg` a plain word, every other field an option. `--help` comes by itself. All attributes are in [cli](../library/terminal/cli.md).

```test
use std.cli
use std.strings

@cli.Help("Keeps notes.")
Command := @cli.Help("add a note") Add(@cli.Rest text: List(str))
    | @cli.Help("list notes") Show(@cli.Short('n') last: Option(int))

main := (sys: System) {
    command: Command = cli.args(&sys)
    command is {
        Add(text) => sys.stdout.print("added: {text.join(" ")}")
        Show(last) => sys.stdout.print("the last {last.or(10)}")
    }
}

read := (words: List(str)) -> Result(Command, cli.Stop) { cli.parse(words) }
test "commands" {
    read(["add", "buy", "tea"]) == Ok(Add(["buy", "tea"]))
    read(["show", "-n", "3"]) == Ok(Show(Some(3)))
    read(["show", "--lsat", "3"]) is Err(cli.Wrong(_))
}
```

`snacc run notes.sn add buy tea` passes `add buy tea` to the program. Without `std.cli`, `sys.args()` is the words as a `List(str)`.

## Environment variables
`sys.env.get` gives an `Option`. A function that takes a `&process.Env` can be tested with made-up ones.

```test
use std.process
use std.testing

port := (env: &process.Env) -> Result(u16, str) {
    Some(text) := env.get("PORT") else => Ok(8080)
    u16.parse(&text).ok_or("PORT is not a port: `{text}`")
}

test "from the environment, or the default" {
    port(&testing.env([])) == Ok(8080)
    port(&testing.env([("PORT", "80")])) == Ok(80)
    port(&testing.env([("PORT", "http")])) is Err(_)
}
```

In the program it is `port(&sys.env)?`. An option of `std.cli` can also fall back to a variable, with `@cli.Env("PORT")`.

## Run another program
`capture` gives the exit code and all that was written, `run` lets the program write to your terminal. The arguments are a list, so nothing has to be quoted, and no shell is involved.

```
use std.io
use std.process
use std.strings
use std.time

main := (sys: System) -> Result((), io.Error) {
    sort := sys.process.program("sort")?
    got := sort.capture(&[], process.Options(stdin = "b\na\n", timeout = Some(10 * time.second)))?
    sys.stdout.print("{got.code}: {got.stdout.trim().lines()}")
    Ok(())
}
```
```output
0: ["a", "b"]
```

Pipes to a program that is running, signals and limits: [process](../library/system/process.md).
