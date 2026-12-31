# std.fs

Tested programs for [std.fs](../fs.md). The first runs on the files of `std.testing`.

```test
use std.fs
use std.lists
use std.paths
use std.testing

test "files" {
    dir := testing.dir([("a.txt", "one\n"), ("src/main.sn", "")])
    fs.read_str(&dir, "a.txt")? == "one\n"
    dir.read("a.txt")?.len() == 4
    mut both := "zero\n".bytes()
    dir.read_into("a.txt", &mut both)?
    both == "zero\none\n".bytes()
    dir.canonicalize("src/../a.txt")? == "a.txt"
    dir.has("a.txt") and not dir.has("b.txt")
    dir.write("b.txt", &"two".bytes())?
    fs.write_str(&dir, "b.txt", "three")?
    dir.write_atomic("b.txt", &"four".bytes())?
    dir.stat("b.txt")?.size == 4
    dir.stat("b.txt")?.id != dir.stat("a.txt")?.id
    dir.rename("b.txt", "c.txt")?
    dir.remove("c.txt")?
    not dir.has("c.txt")
}
test "directories" {
    dir := testing.dir([("src/main.sn", "")])
    fs.make_dirs(&dir, "docs/spec")?
    // As `mkdir -p`, which is fine with what is there.
    fs.make_dirs(&dir, ".")?
    fs.make_dirs(&dir, paths.dir("notes.txt"))?
    dir.rename("src/main.sn", "none/main.sn") is Err(why) and why.what == "none/main.sn"
    dir.rename("none", "other") is Err(why) and why.what == "none"
    dir.make_dir("tests")?
    dir.list(".")?.map((one) { one.name.copy() }) == ["docs", "src", "tests"]
    fs.walk(&dir, "src")?.files()? == ["main.sn"]
    dir.dir("src")?.has("main.sn") and dir.child("src")?.has("main.sn")
    without := fs.walk(&dir, ".", skip = (one) { one.name == "src" })?
    without.entries.map((one) { one.name.copy() }) == ["docs", "docs/spec", "tests"]
    dir.reader("src/main.sn")?.read(10)? == []
    dir.copy("src/main.sn", "tests/main.sn")?
    dir.remove_all("src")?
    not dir.has("src")
}
```

Links, modes and open files are only there on a real system.

```
use std.fs
use std.io
use std.lists
use std.strings

main := (sys: System) -> Result((), io.Error) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    dir := temp.dir()
    file := dir.open("log.txt", fs.New)?
    file.write(&"one\ntwo\n".bytes())?
    file.sync()?
    file.set_mode(fs.mode(6, 0, 0))?
    back := dir.open("log.txt")?
    mut page: List(u8) = []
    sys.stdout.print("{back.read_into(&mut page, 3)?} {back.read_into(&mut page, 100)?} {page.len()}")
    back.seek(4)?
    sys.stdout.print("{file.path()}: {back.len()?} bytes, then {str.from(&back.read(100)?).trim()}")
    file.set_executable()?
    cut := dir.open("cut.txt", fs.New)?
    cut.write(&"long".bytes())?
    cut.truncate(2)?
    sys.stdout.print("{fs.read_str(dir, "cut.txt")?} {dir.canonicalize("./cut.txt")?}")
    dir.remove("cut.txt")?
    dir.copy("log.txt", "copy.txt")?
    sys.stdout.print("{dir.stat("copy.txt")?.mode == dir.stat("log.txt")?.mode}")
    dir.symlink("copy.txt", "link")?
    sys.stdout.print("{dir.read_link("link")?} {dir.stat("link")?.kind} {dir.lstat("link")?.kind}")
    sys.stdout.print("{dir.list(".")?.map((one) { (one.name.copy(), one.kind.copy()) })}")
    dir.make_dir("old")?
    fs.write_str(dir, "old/a.txt", "")?
    dir.remove_all("old")?
    sys.stdout.print("{dir.list(".")?.map((one) { one.name.copy() })}")
    Ok(())
}
```
```output
3 5 8
log.txt: 8 bytes, then two
lo cut.txt
True
copy.txt File Symlink
[("copy.txt", File), ("link", Symlink), ("log.txt", File)]
["copy.txt", "link", "log.txt"]
```

```
use std.fs
use std.io
use std.time

main := (sys: System) {
    temp := sys.fs.temp_dir(sys.env.temp()).expect("a directory")
    dir := temp.dir()
    fs.write_str(dir, "a", &"one").expect("a file")
    waits := (all: List(str), does: () -> Result((), io.Error)) -> bool {
        seen := dir.watch(&all).expect("a watch")
        // Nothing happened yet.
        seen.changed(Some(0)) != Ok(False) => False
        does().expect("a change")
        seen.changed(Some(10 * time.second)) == Ok(True)
    }
    written := waits(["a", "."], () { fs.write_str(dir, "a", &"two") })
    made := waits(["."], () { fs.write_str(dir, "b", &"new") })
    renamed := waits(["a", "."], () { dir.rename("b", "a") })
    sys.stdout.print("{written} {made} {renamed}")
}
```
```output
True True True
```
