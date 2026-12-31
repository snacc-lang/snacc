# std.testing

A test has no `System`. This module gives you in-memory stand-ins for files, streams, the clock and more, and values picked by chance to test with. Pass a stand-in wherever a function takes that part of `sys`. [Tests](../tools/testing.md) says how to write and run them.

## Stand-ins

| Function | Fits |
|---|---|
| `dir([("a/b.txt", "hello")])` | `fs.Reader` and `fs.Writer` |
| `input("text", chunk = int.max(), error = None)` | `io.Reader`, which returns at most `chunk` bytes per read, and fails at the end with the `io.Kind` in `error` |
| `output(capacity = int.max())` with `str()` | `io.Writer`, which is `io.Full` after so many bytes |
| `clock(now)`, which stands still until somebody sleeps | `time.Clock` |
| `env([("PORT", "80")])` | `process.Env` |
| `tasks(seed)`, with `tasks` and `clock` | `tasks.Tasks` and `time.Clock`: a [schedule](concurrency/tasks.md#in-a-test) |
| `entropy(seed)` | `random.Source` |

## Values by chance

`testing.counterexample(holds, tries = 200, seed = 0)` calls `holds` with values picked by chance. It returns the simplest one it found for which `holds` is false, or `None` when all passed. The same seed gives the same values.

## Secrets

`testing.secret(size, work)` calls `work` with secret bytes and returns what it gives. [`snacc test --secrets`](../tools/secrets.md) shows that how long this takes says nothing about them.

| Option | Is |
|---|---|
| `edges` | more secrets of that size to try |
| `only` | the secrets to try instead of the usual ones, when not every one is a key |
| `open` | names of functions that a secret may change, since what they work with is public |

## Example

```test
use std.crypto.constant
use std.fs
use std.io
use std.process
use std.testing
use std.time

greeting := (dir: &fs.Reader, env: &process.Env) -> Result(str, io.Error) { Ok("{fs.read_str(dir, "greeting.txt")?} {env.get("USER").or("you")}") }

test "files and variables" {
    dir := testing.dir([("greeting.txt", "hello")])
    env := testing.env([("USER", "ada")])
    greeting(&dir, &env)? == "hello ada"
    env.names() == ["USER"]
    dir.make_dir("a")?
    dir.write("a/b.txt", &"b".bytes())?
    dir.write_atomic("a/b.txt", &"c".bytes())?
    dir.dir("a")?.read("b.txt")? == "c".bytes() and dir.child("a")?.has("b.txt")
    dir.rename("a/b.txt", "a/c.txt")?
    dir.stat("a/c.txt")?.is_file and dir.lstat("a")?.is_dir
    dir.remove("a/c.txt")?
    dir.copy("greeting.txt", "a/d.txt")?
    dir.reader("a/d.txt")?.read(2)? == "he".bytes()
    mut out: List(u8) = []
    dir.read_into("a/d.txt", &mut out)? == () and out.len() == 5
    dir.canonicalize("a/../a/d.txt")? == "a/d.txt"
    dir.remove_all("a/d.txt")?
    dir.list("a")?.len() == 0
    not dir.has("a/c.txt")
}
test "time stands still" {
    clock := testing.clock(5)
    clock.sleep(time.second)?
    clock.now() == time.second + 5
    clock.steady() == time.second + 5
}
test "streams" {
    from := testing.input("abc", chunk = 2)
    from.read(10)? == "ab".bytes()
    out := testing.output(capacity = 2)
    out.write(&"ab".bytes())?
    out.write(&"c".bytes()) is Err(error) and error.kind == io.Full
    out.str() == "ab"
    // It can seek, so it stands in for a file that is only read.
    from.len()? == 3
    from.seek(1)?
    from.read(8)? == "bc".bytes()
}
test "numbers by chance are the same each time" {
    testing.entropy(1).bytes(4) == testing.entropy(1).bytes(4)
    testing.entropy(1).seed() == testing.entropy(1).seed()
}
test "a compare that takes as long for each code" {
    same := testing.secret(8, (code) { constant.equal_bytes(code, &"12345678".bytes()).reveal() })
    not same
}
test "values by chance" {
    testing.counterexample((n: &int) { n < 1000 }) == Some(1000)
    testing.counterexample((n: &u8) { n >= 0 }) == None
}
test "tasks in many orders" {
    for seed in 0..20 {
        run := testing.tasks(seed)
        count := run.tasks.shared(0)
        for _ in run.tasks.over(&[1, 2, 3], 3, (n) { _ = run.clock.sleep(n * time.hour), count.change((all) { all += n }) }) { }
        count.get() == 6
        run.clock.now() == 3 * time.hour
    }
}
```

## std.testing.chance

This is where `testing.counterexample` comes from, as `chance.counterexample`.

```test
use std.testing.chance

test "the simplest value that fails" {
    chance.counterexample((xs: &List(int)) { xs.len() < 3 }) == Some([0, 0, 0])
    chance.counterexample((n: &u64) { n == n }) == None
}
```

## std.check

Use this to write a [check of your own](../tools/checks.md#checks-of-your-own) for a package: it has what a check sees and reports. `check.Allow` silences a finding.

### A file
A `check.Module` has the `path`, `text` and `nodes` of a file, and these methods:

| Method | Gives |
|---|---|
| `source` | the text of a node |
| `all` | the nodes of a kind |
| `calls` | the nodes that call a name |
| `parts` | the direct children of a node |
| `found` | a finding about a node. `try` on it adds what to write instead |

```test
use std.check

test "a module" {
    nodes := [
        check.Node(check.Name, 5, 6, 1, "a")
        check.Node(check.Call, 0, 7, -1, "show")
    ]
    m := check.Module("main.sn", "show(a)", nodes)
    m.all(check.Name) == [0]
    m.calls("show") == [1]
    m.parts(1) == [0]
    m.source(0) == "a"
    found := m.found(0, "a short name").try("say what it is", "answer")
    found.from == 5 and found.help is Some(_)
}
```

### Running one
`snacc check` calls `judged`: it passes the files to your rules as JSON and returns their findings as JSON.

```test
use std.check

none := (_m: &check.Module) -> List(check.Finding) { [] }

test "nothing found" { check.judged(&[none], "[]") == "[]" }
```
