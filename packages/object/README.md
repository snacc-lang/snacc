# object

Writes executable files for Linux, Windows and macOS. You bring the machine code, and `object` makes the ELF, PE or Mach-O file around it, with no linker and on any system. The snacc compiler writes its own programs with it.

```sh
snacc package add https://github.com/snacc-lang/snacc --dir packages/object
```

This makes a program for Linux that does nothing but exit with 42:

```
use object

main := (sys: System) -> Result {
    mut program := object.Program.new(object.X86, object.Linux)
    // mov edi, 42; mov eax, 60; syscall
    code: List(u8) = [0xBF, 42, 0, 0, 0, 0xB8, 60, 0, 0, 0, 0x0F, 0x05]
    program.start = program.push!(&code, .Execute)
    file := sys.fs.open("answer", .New)?
    file.write(&program.write()?)?
    file.set_executable()?
    Ok(())
}
```

```sh
$ ./answer; echo $?
42
```

## A program

`Program.new(cpu, system)` is an empty one, for `object.X86` or `object.Arm`, and `object.Linux`, `object.Windows` or `object.Macos`. All are 64-bit.

| | |
|---|---|
| `push!(&bytes, rights, size = 0)` | adds a segment and gives its address. `rights` is `Read`, `Write` or `Execute`, and up to `size` there are zeros behind the bytes |
| `import!(functions)` | asks for functions of libraries. For each it gives the address of a word, where the function's own address stands when the program starts |
| `write()` | `Result(List(u8), object.Error)`, the bytes of the file |

And these fields can be set:

| Field | |
|---|---|
| `start` | the address of the first instruction |
| `stack` | bytes of stack, on Windows. The other systems decide for themselves |
| `loader` | the program that brings the libraries on Linux, such as `/lib64/ld-linux-x86-64.so.2` |
| `local` | zeros that each thread has for itself, on Linux |
| `debug` | a `Debug` with the names of functions and sections like `.debug_line`, on Linux |
| `moves` | where words stand that are addresses, on ARM for macOS and Windows, which put a program where they want |
| `name` | what the signature calls the program, on macOS for ARM |

## Functions of libraries

Windows and macOS want to be asked through their libraries. Import first, since the code needs to know where the words are:

```
use object
use std.encoding.binary

pub program := () -> Result(List(u8), object.Error) {
    mut program := object.Program.new(object.X86, object.Windows)
    exit := program.import!([object.Import("kernel32.dll", "ExitProcess")])[0]
    // sub rsp, 40; mov ecx, 42; call [exit]
    mut code: List(u8) = [0x48, 0x83, 0xEC, 40, 0xB9, 42, 0, 0, 0, 0xFF, 0x14, 0x25]
    binary.push(&mut code, u32(exit))
    program.start = program.push!(&code, .Execute)
    program.write()
}
```

On Linux a library is a name like `libc.so.6`, and on macOS a path like `/usr/lib/libSystem.B.dylib`.

## Your own layout

When you know where everything stands, make the `Program` yourself. Its `bytes` are the whole content of the file, and begin with `object.head(cpu, system, segments)` zeros for the headers. A `Segment` says which of them stand at which address, so nothing is copied:

```
use object

pub file := (bytes: List(u8), start: int) -> Result(List(u8), object.Error) {
    size := bytes.len()
    object.Program(object.X86, object.Linux, bytes, [
        object.Segment(.Execute, 0x40_0000, size, 0, size)
        object.Segment(.Write, 0x80_0000, 64 * 1024)
    ], start).write()
}
```

- Segments with other rights are on other pages: `object.page(cpu, system)`.
- `object.place(&mut imports, system, address)` gives each import its word and says how many bytes that takes.
- Windows wants its sections without gaps, and macOS wants every segment on a page, in the file too.

What cannot work is an `object.Error` and never a panic: segments that overlap, a start outside the code, a name with a zero byte. `error.str()` says which address is wrong.

On Windows for ARM a program is moved like on macOS, so its code finds its data by its own place (`adr`, `adrp`), and every address that stands in data is in `moves`. Windows takes 95 segments at most.

`object` writes programs. It does not read them, and makes no object files or shared libraries. On macOS for ARM they get the signature that the system asks for, without an identity in it.

`snacc test` runs the tests, and `snacc run tests/native.sn` writes programs for the system it's on and starts them. It uses nothing but `std`, and no `raw`.
