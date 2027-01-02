# std.cli

Tested examples for [std.cli](../cli.md).

```test
use std.ansi
use std.cli
use std.strings
use std.time

@cli.Help("Greets people.") @cli.Version("1.0")
Config := (
    @cli.Arg @cli.Help("who to greet")
    names: List(str)
    @cli.Short('l') @cli.Help("in capitals")
    loud: bool
    @cli.Env("TIMES")
    times: u8 = 1
)
read_words := (words: List(str)) -> Result(Config, cli.Stop) { cli.parse(words, name = "greet") }

// In a program: `config: Config = cli.args(&sys)`.
test "a command line" {
    read_words(["ann", "bob", "-l", "--times", "2"]) == Ok(Config(["ann", "bob"], True, 2))
    read_words(["--help"]) is Err(stop) and stop is cli.Shown(_) and stop.str().has("Greets people.")
    read_words(["--laud"]) is Err(cli.Wrong(text)) and text.has("--loud")
}
test "from the environment" {
    config: Result(Config, cli.Stop) = cli.parse(["ann"], env = (name) { { name == "TIMES" => Some("3"), None } })
    config.map((it) { it.times }) == Ok(3)
}

@cli.Name("notes")
Tool := (@cli.Count @cli.Short('v') verbose: int, @cli.Command does: Command)
Command := @cli.Help("add a note") @cli.Alias(["new"]) Add(@cli.Rest text: List(str)) | @cli.Help("list notes") Show(@cli.OneOf("how") all: bool, @cli.OneOf("how") @cli.Value("N") last: Option(int))

test "commands" {
    read := (words: List(str)) -> Result(Tool, cli.Stop) { cli.parse(words) }
    read(["-vv", "new", "buy", "tea"]) == Ok(Tool(2, Add(["buy", "tea"])))
    read(["show", "--last", "3"]) == Ok(Tool(0, Show(False, Some(3))))
    read(["show", "--all", "--last", "3"]) is Err(cli.Wrong(_))
}
Look := (
    @cli.LastOf("color") color: bool
    @cli.LastOf("color") plain: bool
    @cli.LastOf("width") width: int = 80
    @cli.Dashed @cli.Short('e') words: List(str)
)
test "the last one counts" {
    read: Result(Look, cli.Stop) = cli.parse(["--color", "--width", "9", "--plain", "--width", "7", "-e", "-x"])
    read == Ok(Look(False, True, 7, ["-x"]))
}
test "numbers and times above 0" {
    read: Result(Limited, cli.Stop) = cli.parse(["--jobs", "4", "--timeout", "1m30s"])
    read == Ok(Limited(cli.Positive(4), cli.Duration(90 * time.second)))
    cli.Positive.parse("0") is Err(_) and cli.Duration.parse("-5s") is Err(_)
    cli.Duration.parse("2") == Ok(cli.Duration(2 * time.second))
}
Limited := (jobs: cli.Positive, timeout: cli.Duration)
test "a type of its own" {
    read: Result(Sized, cli.Stop) = cli.parse(["--size", "2x3"])
    read == Ok(Sized(Size(2, 3)))
}
Sized := (size: Size)
Size := (width: int, height: int) {
    pub parse := (text: &str) -> Result(Size, str) {
        Some((width, height)) := text.cut("x") else => Err("expected WIDTHxHEIGHT")
        Ok(Size(int.parse(width).ok_or("no width")?, int.parse(height).ok_or("no height")?))
    }
}
Filter := (
    @cli.Delimiter(",") only: List(str)
    at: Option(str)
    @cli.Requires("at") type: bool
    most: cli.Size = cli.Size(1024)
)
test "several values in one word, a size, and an option that needs another" {
    read := (words: List(str)) -> Result(Filter, cli.Stop) { cli.parse(words) }
    read(["--only", "a,b", "--most", "10Mi"])
        == Ok(Filter(["a", "b"], None, False, cli.Size(10 * 1024 * 1024)))
    read(["--type"]) is Err(cli.Wrong(text)) and text.has("--type needs --at")
    cli.Size.parse("2kB") == Ok(cli.Size(2000))
    cli.Size(2 * 1024).str() == "2Ki"
}
Format := Json | @cli.Alias(["yml"]) Yaml
Files := (
    @cli.Short('c') @cli.Alias(["colour", "C"]) color: bool
    @cli.Command does: Action
)
Action :=
    @cli.Alias(["ls"], deprecated = ["dir"])
    Entries(format: Format = Json) |
    Remove
test "aliases" {
    read := (words: List(str)) -> Result(Files, cli.Stop) { cli.parse(words) }
    read(["-C", "ls", "--format", "yml"]) == Ok(Files(True, Entries(Yaml)))
    read(["--colour", "dir"]) == Ok(Files(True, Entries(Json)))
    none: Option(Files) = None
    cli.notes(["dir"], &none) == ["dir is deprecated, use entries"]
}
test "aliases of a user" {
    all := cli.Aliases.new([cli.Expansion("j", ["entries", "--format", "json"])])
    got: Result(Files, cli.Stop) = cli.parse(["-c", "j"], aliases = Some(all))
    got == Ok(Files(True, Entries(Json)))
    // In a program: `files: Files = cli.args(&sys, aliases = Some(all))`.
}
test "completion in a shell" {
    none: Option(Tool) = None
    cli.complete(&["sh"], &none)?.len() == 1
    cli.script(cli.Bash, "notes", "notes complete").has("complete")
    cli.quoted("a b") == "'a b'"
}
Named := (define: List((name: str, value: str)) = [], size: Option((int, int)) = None, @cli.Arg file: str)

test "an option that takes two words" {
    read := (words: List(str)) -> Result(Named, str) {
        cli.parse(words).map_err((stop: cli.Stop) -> str { stop.str() })
    }
    read(["--define", "a", "1", "f", "--define=b", "-2", "--size", "3", "4"])
        == Ok(Named([("a", "1"), ("b", "-2")], Some((3, 4)), "f"))
    read(["f"]) == Ok(Named([], None, "f"))
    read(["--size", "1", "x", "f"]) is Err(what) and what.has("x is no whole number")
    read(["--define", "a"]) is Err(short) and short.has("--define needs 2 values: NAME VALUE")
    read(["--help"]) is Err(help) and help.has("--define NAME VALUE") and help.has("--size VALUE VALUE")
    none: Option(Named) = None
    cli.complete(&["--define", "a", ""], &none) is Err(wanted) and wanted.str() == "--define NAME VALUE"
}
```
