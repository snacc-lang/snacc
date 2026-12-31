# std.cli.settings

`cli.args(&sys, settings = settings.load(&sys, "server.toml"))`, with `use std.cli.settings`, fills what neither the command line nor the environment gives from a TOML file. The order is: command line, environment, file, default.

A key is the long name of an option (`dry-run` for the field `dry_run`, `no-color` for a `bool` that is on by default), and the options of a command stand in a table of its name. A list option takes an array, or one text that its delimiter splits. Arguments that are given by their place cannot be set in a file.

A key, the table of a command and a value can each be an [alias](cli.md#aliases), and a deprecated one is noted. With `aliases = Some(cli.Aliases.new(file = True))` the table `aliases` holds those of the user, each an array of words, as `l = ["log", "--limit", "5"]`, and `args` reads it.

An error about a value names where it is from: `port in server.toml:1:8`, or `PORT in the environment`. A key that no option has is an error, and so is a file that is no TOML. A file that is not there gives nothing; one that cannot be read ends the program.

Only a program that uses `std.cli.settings` carries the reader of TOML. Another format is a module of its own that gives a `List(cli.Setting)`; `cli.parse` takes the same list.

## Example

```test
use std.cli
use std.cli.settings
use std.strings

Server := (@cli.Env("PORT") port: u16 = 8080, host: str = "localhost", @cli.Delimiter(",") tag: List(str), verbose: bool)

// In a program: `config: Server = cli.args(&sys, settings = settings.load(&sys, "server.toml"))`.
test "settings from a file" {
    text := "host = \"0.0.0.0\"\nport = 1\ntag = [\"a\", \"b,c\"]\nverbose = true\n"
    load := (words: List(str), port: Option(str), file: str) -> Result(Server, str) {
        env := (name: &str) -> Option(str) { { name == "PORT" => port.copy(), None } }
        got: Result(Server, cli.Stop) =
            cli.parse(words, env = env, settings = settings.parse("server.toml", file)?)
        got.map_err((stop) { stop.str() })
    }
    // The command line goes before the environment, that before the file, that before the default.
    load([], None, text.copy()) == Ok(Server(1, "0.0.0.0", ["a", "b,c"], True))
    load(["--host", "h"], Some("9"), text.copy()) == Ok(Server(9, "h", ["a", "b,c"], True))
    load([], None, "") == Ok(Server(8080, "localhost", [], False))
    // One text is split as a word of the line is.
    load([], None, "tag = \"x,y\"") == Ok(Server(8080, "localhost", ["x", "y"], False))
    // An error says where the value is from.
    load([], None, "port = \"x\"") is Err(a) and a.has("port in server.toml:1:8")
    load([], Some("x"), text) is Err(b) and b.has("PORT in the environment")
    load([], None, "hots = 1") is Err(c) and c.has("did you mean host?")
    load([], None, "host = ") is Err(d) and d.has("server.toml:1:8")
}
@cli.Name("build")
Build := (@cli.Command does: Task)
Task := Compile(jobs: int = 1) | Clean(@cli.OneOf("what") all: bool, @cli.OneOf("what") cache: bool)

test "settings for a command" {
    load := (words: List(str), file: str) -> Result(Build, str) {
        got: Result(Build, cli.Stop) = cli.parse(words, settings = settings.parse("b.toml", file)?)
        got.map_err((stop) { stop.str() })
    }
    text := "[compile]\njobs = 4\n[clean]\nall = true\n"
    load(["compile"], text.copy()) == Ok(Build(Compile(4)))
    load(["clean"], text.copy()) == Ok(Build(Clean(True, False)))
    // One that is typed puts its rivals in the file aside.
    load(["clean", "--cache"], text) == Ok(Build(Clean(False, True)))
    load(["clean"], "[clean]\nall = true\ncache = true") is Err(a) and a.has("conflict")
    load(["compile"], "jobs = 4") is Err(b) and b.has("unknown setting")
    load(["compile"], "[compile]\njobs = [1]") is Err(c) and c.has("not an array")
    load(["compile"], "[complie]\njobs = 1") is Err(d) and d.has("did you mean compile?")
}
```

`load` reads the file of a program.

```
use std.cli
use std.cli.settings

Config := (port: int = 8080)

main := (sys: System) {
    // One that is not there gives nothing.
    config: Config = cli.args(&sys, settings = settings.load(&sys, "app.toml"))
    sys.stdout.print("{config.port}")
}
```
```output
8080
```
