# std.testing

A test has no `System`. This module gives you in-memory stand-ins for files, streams, the clock and more, and values picked by chance to test with. Pass a stand-in wherever a function takes that part of `sys`. [Tests](../tools/testing.md) says how to write and run them.

## Stand-ins

| Function | Fits |
|---|---|
| `dir([("a/b.txt", "hello")])` | `fs.Reader`, `fs.Writer` and `fs.Opener(testing.File)` |
| `input("text", chunk = int.max(), error = None)` | `io.Reader`, which returns at most `chunk` bytes per read, and fails at the end with the `io.Kind` in `error` |
| `output(most = int.max())` with `str()` | `io.Writer`, which is `io.Full` after so many bytes |
| `pipe(most = 65_536)`, both ends of a connection | `http.Transport`, `tls.Transport`, `io.Reader` and `io.Writer`, as a `net.Stream` is |
| `listener()`: `dial()` gives a client its end, and `incoming()` goes over those of the server | a [server and its client](network/examples/http.md) in one test |
| `clock(now)`, which stands still until somebody sleeps | `time.Clock` |
| `env([("PORT", "80")])` | `process.Env` |
| `tasks(seed)`, with `tasks` and `clock` | `tasks.Tasks` and `time.Clock`: a [schedule](concurrency/tasks.md#in-a-test) |
| `entropy(seed)` | `random.Source` |

## Files that are opened

`dir.open` gives a `testing.File`, which is an `fs.Handle` as an `fs.File` is, so a log or a database can be tested without a disk. It stays with its file through `rename` and `remove`. `sync` has nothing to do, and nothing is lost that was not synced.

```test
use std.fs
use std.io
use std.testing

// Adds a line to a log, and it is on the disk when this returns.
log(F: fs.Handle, D: fs.Opener(F)) := (dir: &D, line: str) -> Result((), io.Error) {
    file := dir.open("log", fs.Append, fs.mode(6, 4, 4))?
    file.write(&"{line}\n".bytes())?
    file.sync()
}

test "a log grows" {
    dir := testing.dir([])
    log(&dir, "one")?
    log(&dir, "two")?
    fs.read_str(&dir, "log")? == "one\ntwo\n"
}
```

## Values by chance

`testing.counterexample(holds, tries = 200, seed = 0, cases = [])` calls `holds` with the `cases`, then with values picked by chance. It returns the simplest one it found for which `holds` is false, or `None` when all passed. The same seed gives the same values. [`snacc test --fuzz`](../tools/fuzzing.md) searches for longer.

## Panics

`testing.panics(work)` runs `work` and gives the code of the panic it ends with, or `None` when it comes to its end. A panic without a code, like that of `panic("no more")`, gives the first line of its message.

Nothing comes back from a panic, so `work` runs in a process of its own: the same test, from its start up to this call. What `work` changes is therefore not seen behind it, and a test with many calls runs its beginning as often. It is for the thread of the test itself, not for a task.

A test that `snacc test` runs hands over the values of an assertion that failed as they are, so that its program is small and compiles fast. `testing.worded(said)` puts them into words in what the test wrote. Only a tool that starts such a program itself needs that. The one of `snacc build --tests` writes the words itself.

## Systems

`@testing.Only([.Linux])` in front of a test names each `testing.Platform` it is for: `Linux`, `Windows`, `Macos`. [On another one it is skipped](../tools/testing.md#tests-for-some-systems).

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
    greeting(&dir, &env)? == "hello ada" and env.names() == ["USER"]
    dir.make_dir("a")?
    dir.write("a/b.txt", &"b".bytes())?
    dir.write_atomic("a/b.txt", &"c".bytes())?
    dir.dir("a")?.read("b.txt")? == "c".bytes() and dir.child("a")?.has("b.txt")
    dir.rename("a/b.txt", "a/c.txt")?
    dir.stat("a/c.txt")?.kind is File and dir.lstat("a")?.kind is Dir
    dir.remove("a/c.txt")?
    dir.copy("greeting.txt", "a/d.txt")?
    dir.reader("a/d.txt")?.read(2)? == "he".bytes()
    mut out: List(u8) = []
    dir.read_into("a/d.txt", &mut out)? == () and out.len() == 5
    dir.canonicalize("a/../a/d.txt")? == "a/d.txt"
    dir.remove_all("a/d.txt")?
    dir.list("a")?.len() == 0 and not dir.has("a/c.txt")
}
test "time stands still" {
    clock := testing.clock(5)
    clock.sleep(time.second)?
    clock.now() == time.second + 5 and clock.steady() == clock.now()
}
test "streams" {
    from := testing.input("abc", chunk = 2)
    from.read(10)? == "ab".bytes()
    out := testing.output(most = 2)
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
test "a panic is a value" {
    xs := [1, 2]
    testing.panics(() { xs[2] }) == Some("index.item.bounds")
    testing.panics(() { panic("no more") }) == Some("no more")
    testing.panics(() { xs[1] }) == None
}
test "nothing was handed over" { testing.worded("1 passed\n") == "1 passed\n" }
@testing.Only([.Linux, .Macos, .Windows])
test "for each system" { testing.Platform.Macos.str() == "macOS" }
test "values by chance" {
    testing.counterexample((n: &int) { n < 1000 }) == Some(1000)
    testing.counterexample((n: &int) { n != 123_456_789 }, cases = [123_456_789]) == Some(123_456_789)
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
