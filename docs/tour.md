# Tour

The language in eight short examples and one small program, all of which you can run. [Install snacc](start.md) first. The [language](language/README.md) pages have every detail.

## 1. A program
```
main := (sys: System) {
    name := "world"
    sys.stdout.print("hello {name}, {1 + 2}")
}
```
```output
hello world, 3
```
`:=` defines a name, for a value and for a function. Braces in a string hold an expression. `sys` is the access to the outside.

## 2. Variables and types
```
main := (sys: System) {
    mut count := 1
    count += 1
    ratio: f64 = 0.5
    small := u8(200)
    xs := [1, 2, 3]
    sys.stdout.print("{count} {ratio} {small} {xs} {xs[0]} {xs.len()}")
}
```
```output
2 0.5 200 [1, 2, 3] 1 3
```
Only a `mut` changes. Types are inferred inside a function and written after `:`. `int` has 64 bits. An overflow or a bad index panics.

## 3. Functions and control flow
```
grade := (points: int, most: int = 100) -> str {
    points * 2 >= most => "passed"
    "failed"
}
main := (sys: System) {
    for points in [40, 60] { sys.stdout.print("{points}: {grade(points, most = 120)}") }
}
```
```output
40: failed
60: passed
```
The last line of a block is its value. `condition => value` ends the block early with that value. `while` also loops, and like `if` it only runs statements: to choose a value, write `{ condition => a, b }`.

## 4. Records and variants
```
Shape := Circle(radius: f64) | Rectangle(width: f64, height: f64) {
    area := (&self) -> f64 {
        self is {
            Circle(radius) => 3.14 * radius * radius
            Rectangle(width, height) => width * height
        }
    }
}
main := (sys: System) {
    for shape in &[Circle(1.0), Rectangle(2.0, 3.0)] { sys.stdout.print("{shape.area()}") }
}
```
```output
3.14
6.0
```
A record has fields, a variant type is one of several cases. `is` matches a value and must cover every case. Functions between the braces are methods, and `&self` lends them the value to read, as [section 6](#6-ownership) says.

## 5. Missing values and errors
```
port := (text: str) -> Result(int, str) {
    n := int.parse(text).ok_or("`{text}` is not a number")?
    Ok(n)
}
main := (sys: System) {
    for text in ["80", "x"] { sys.stdout.print("{port(text)}") }
}
```
```output
Ok(80)
Err("`x` is not a number")
```
There is no null and there are no exceptions. `Option(T)` is `Some(value)` or `None`, `Result(T, E)` is `Ok(value)` or `Err(error)`. `?` takes the value, or returns the `None` or `Err` to the caller.

## 6. Ownership
```
total := (xs: &List(int)) -> int { mut sum := 0, for x in xs { sum += x }, sum }
double := (xs: &mut List(int)) { for x in &mut xs { x = x * 2 } }
main := (sys: System) {
    mut xs := [1, 2, 3]
    double(&mut xs)
    sys.stdout.print("{total(&xs)}")
    ys := xs
    sys.stdout.print("{ys}")
}
```
```output
12
[2, 4, 6]
```
No garbage collector: each value has one owner and is freed with it. `ys := xs` moves the list, so `xs` is gone, and `xs.copy()` makes a second one. Numbers and strings are copied. `&x` lends for reading, `&mut x` for changing, and no reference outlives its value.

## 7. Modules
```
use std.maps
use std.strings
main := (sys: System) {
    mut counts: maps.Map(str, int) = maps.Map.new()
    for word in "to be or not to be".words() { counts.entry(word, 0) += 1 }
    sys.stdout.print("{counts.pairs().list()}")
}
```
```output
[("to", 2), ("be", 2), ("or", 1), ("not", 1)]
```
`use std.maps` is a module of the library, `use shapes.circle` the file `shapes/circle.sn` next to `main.sn`. A definition is for its own file until it says `pub`. A method that changes its value needs a `mut` to change, as `counts` is here.

## 8. The outside world
```
use std.(fs, io, strings)
count := (dir: &fs.Reader, path: str) -> Result(int, io.Error) {
    Ok(fs.read_str(dir, path)?.lines().len())
}
main := (sys: System) -> Result((), io.Error) {
    temp := sys.fs.temp_dir(sys.env.temp())?
    fs.write_str(temp.dir(), "a.txt", "one\ntwo\n")?
    sys.stdout.print("{count(temp.dir(), "a.txt")?} lines, {sys.args().len()} arguments")
    Ok(())
}
```
```output
2 lines, 0 arguments
```
`print` ends the line, unless you give it another `end`. A line that somebody types comes from `sys.stdin`, and [std.io](library/system/io.md) reads it. `sys` has `fs`, `net`, `clock`, `env`, `process` and more. Hand a function only the part that it needs, and its signature says what it can do. A test hands it a stand-in. For work on all cores and many requests at once, see [concurrency](guide/concurrency.md).

## 9. A small program
`tally` prints the five most frequent words of a file, the most frequent first. Put it in `tally/main.sn`. Here `(entry) { ... }` is a function without a name, a bare `Result` is `Result((), any Error)` with `()` for no value, and `take(5)` gives the first five items.
```test
use std.(fs, lists, maps, sort, strings)
Entry := (word: str, times: int)
tally := (text: &str) -> List(Entry) {
    mut counts: maps.Map(str, int) = maps.Map.new()
    for word in text.lower().words() { counts.entry(word, 0) += 1 }
    mut entries: List(Entry) = []
    for (word, times) in counts.pairs() { entries.push(Entry(word, times)) }
    entries.sorted_on((entry) { (-entry.times, entry.word) })
}

main := (sys: System) -> Result {
    args := sys.args()
    args.len() != 1 => Err("usage: tally FILE")
    text := fs.read_str(&sys.fs, args[0])?
    for entry in &tally(&text).take(5) { sys.stdout.print("{entry.times} {entry.word}") }
    Ok(())
}
test "the most frequent word comes first" {
    tally("to be or not To be")[0] == Entry("be", 2)
}
```
`snacc run tally notes.txt` runs it on a file, and `snacc test tally` runs the test: every `bool` on a line of its own has to be true. The [guide](guide/README.md) has more programs.
