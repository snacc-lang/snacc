# Projects

## Split a program into files
`use shapes.circle` is the file `shapes/circle.sn` next to `main.sn`, and `pub` shows a definition to other files.

```sh
app/main.sn           use shapes.circle
                      main := (sys: System) { sys.stdout.print("{circle.area(2.0)}") }
app/shapes/circle.sn  pub area := (r: f64) -> f64 { 3.14 * r * r }
```

`snacc run app` prints `12.56`.

## Make a package
A package is a directory with a `package.sn`, which names what others see. A program lists its packages in a `package.sn` of its own, next to `main.sn`.

```sh
app/package.sn            use std.package
                        uses := [package.Dir("shapes")]
app/main.sn             use shapes
                        main := (sys: System) { sys.stdout.print("{shapes.area(2.0)}") }
app/shapes/package.sn     use circle
                        pub area := circle.area
app/shapes/circle.sn    pub area := (r: f64) -> f64 { 3.14 * r * r }
```

`snacc run app` prints `12.56`, and `snacc test app/shapes` runs the tests of the package. A package from a git address is added with `snacc package add URL`: [packages](../tools/packages.md).

## Test without the real world
A function that takes `&fs.Reader`, `&time.Clock` or `&process.Env` instead of `sys` gets a stand-in from `std.testing` in a test. `snacc test FILE` runs the tests.

```test
use std.fs
use std.io
use std.testing
use std.time

greeting := (dir: &fs.Reader, clock: &time.Clock) -> Result(str, io.Error) {
    Ok("{fs.read_str(dir, "name")?} at {clock.now() / time.second}")
}

test "greets whoever the file names" {
    dir := testing.dir([("name", "ada")])
    greeting(&dir, &testing.clock(5 * time.second)) == Ok("ada at 5")
    greeting(&testing.dir([]), &testing.clock(0)) is Err(why) and why.kind == io.NotFound
}
```

Every line of a test that is a `bool` has to be `True`, and a failed one shows the values: [tests](../tools/testing.md).

## Call a C library
C can do whatever the process can, so it is only allowed in a package that the program has marked `raw = True`, in a file whose first line, such as `pub(package)`, says who may use it. A program that calls C is loaded by the system like any other, the rest of snacc stays static.

```sh
app/package.sn          use std.package
                      uses := [package.Dir("libc", raw = True)]
app/main.sn           use libc
                      main := (sys: System) { sys.stdout.print("{libc.absolute(-5)}") }
app/libc/package.sn     use calls
                      pub absolute := calls.absolute
app/libc/calls.sn     pub(package)

                      use std.c

                      @c.library("c")
                      abs: (n: i32) -> i32

                      pub absolute := (n: int) -> int { int(abs(i32(n))) }
```

`snacc run app` prints `5`. `snacc util bindings HEADER LIBRARY` writes the declarations of a header, and `--guard` checks what C does to your memory: [C](../library/system/c.md).
