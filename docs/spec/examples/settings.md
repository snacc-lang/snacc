# std.cli.settings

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
