# Tour

What you need to read and write programs. The [spec](spec/README.md) has the details.

## Start
```sh
./build          # makes bin/snacc, put it on your PATH
snacc new hello  # creates hello/main.sn
snacc run hello
```

`snacc check` only reports errors. With an [editor](editors.md) set up you see them while you type.

## A program
```
main := (sys: System) {
    name := "world"
    sys.stdout.print("hello {name}, {1 + 2}\n")
}
```
```output
hello world, 3
```

A program starts at `main`. `sys` is its access to the outside: output, files, network, clock. A function without it cannot reach any of them.

`:=` defines a name, for a value and for a function. Braces in a string hold an expression.

## Variables and types
```
main := (sys: System) {
    var count := 1
    count += 1
    ratio: f64 = 0.5
    small := u8(200)
    xs := [1, 2, 3]
    sys.stdout.print("{count} {ratio} {small} {xs} {xs[0]} {xs.len()}\n")
}
```
```output
2 0.5 200 [1, 2, 3] 1 3
```

Only a `var` can change. Types are inferred inside a function and can be written after `:`. `int` has 64 bits. An overflow or an index out of bounds panics: the program ends and prints where.

## Functions and control flow
```
grade := (points: int, most: int = 100) -> str {
    points * 2 >= most => "passed"
    "failed"
}

main := (sys: System) {
    for points in [40, 60] { sys.stdout.print("{points}: {grade(points)}\n") }
    var n := 1
    while n < 100 { n *= 2 }
    if n > 100 { sys.stdout.print("{grade(n, most = 300)}\n") }
}
```
```output
40: failed
60: passed
failed
```

The last line of a block is its value. `condition => value` ends the block early with that value. `if` only runs statements: to choose a value, write `{ condition => a, b }`.

## Records and variants
```
Shape := Circle(radius: f64) | Rectangle(width: f64, height: f64) {
    area := (&self) -> f64 {
        self is {
            Circle(radius) => 3.14 * radius * radius
            Rectangle(width, height) => width * height
        }
    }
}
Item := (name: str, shape: Shape)
main := (sys: System) {
    for item in &[Item("disc", Circle(1.0)), Item("card", Rectangle(2.0, 3.0))] { sys.stdout.print("{item.name}: {item.shape.area()}\n") }
}
```
```output
disc: 3.14
card: 6.0
```

A record has fields, a variant type is one of several cases. `is` matches a value and must cover every case. Functions between the braces are methods.

## Missing values and errors
```
port := (text: str) -> Result(int, str) {
    n := int.parse(text).ok_or("`{text}` is not a number")?
    n > 65535 => Err("{n} is too large")
    Ok(n)
}

main := (sys: System) {
    for text in ["80", "x", "70000"] { sys.stdout.print("{port(text)}\n") }
}
```
```output
Ok(80)
Err("`x` is not a number")
Err("70000 is too large")
```

There is no null and there are no exceptions. `Option(T)` is `Some(value)` or `None`, `Result(T, E)` is `Ok(value)` or `Err(error)`. `?` takes the value, or returns the `None` or `Err` to the caller.

## Ownership
```
total := (xs: &List(int)) -> int { var sum := 0, for x in xs { sum += x }, sum }
double := (xs: &var List(int)) { for x in &var xs { x = x * 2 } }
main := (sys: System) {
    var xs := [1, 2, 3]
    double(&var xs)
    sys.stdout.print("{total(&xs)}\n")
    ys := xs
    sys.stdout.print("{ys}\n")
}
```
```output
12
[2, 4, 6]
```

There is no garbage collector: each value has one owner and is freed with it. `ys := xs` moves the list, and `xs` can no longer be used. `xs.copy()` makes a second one. Numbers and strings are copied. `&x` lends for reading, `&var x` for changing, and the compiler checks that no reference outlives its value.

## Modules
```
use std.maps
use std.strings

main := (sys: System) {
    var counts: maps.Map(str, int) = maps.Map.new()
    for word in "to be or not to be".words() { counts.update!(word, 0, (n) { n + 1 }) }
    sys.stdout.print("{counts.entries()}\n")
}
```
```output
[("to", 2), ("be", 2), ("or", 1), ("not", 1)]
```

`use std.maps` imports a module of the library, `use shapes.circle` the file `shapes/circle.sn` next to `main.sn`. A definition is for its own file until it says `pub`. `(n) { n + 1 }` is a function without a name.

## Tests
```test
double := (n: int) -> int { n * 2 }
test "double" { double(2) == 4 }
```

Tests are written beside the code. Every `bool` on a line of its own is an assertion. `snacc test` runs them.

## Next
| Page | For |
|---|---|
| [library](spec/library.md), [std](spec/std.md), [examples](spec/examples/) | what is there to use. `snacc doc strings` shows a module in the terminal |
| [system](spec/system.md) | files, network, processes |
| [generics](spec/generics.md), [concurrency](spec/concurrency.md) | code for many types, work on several cores |
