# std.testing

What a function takes from `sys` can be one of these in a test.

```test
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
