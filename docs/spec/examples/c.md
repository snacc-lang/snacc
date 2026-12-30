# std.c

What needs no library to be called. The functions of one are in [c](../c.md).

```test
use std.c

test "which library" {
    z := c.library("z", version = "1")
    z.named("adler32") == c.Library(z.file, "adler32")
}
test "how a value is passed" { c.Variadic != c.Fixed }
test "memory and pointers" {
    mut memory: c.Memory(i32) = c.Memory.new(2)
    memory.set!(&i32(7), 1)
    memory.len() == 2 and memory.get(1) == i32(7)
    memory.list() == [i32(0), i32(7)]
    c.Memory.from(&[i32(3)]).get() == i32(3)
    start := memory.pointer()
    not start.is_null() and start.at(1).address == start.address + 4
    none: c.Pointer(i32) = c.Pointer.null()
    none.is_null()
}
test "what C reads" {
    text := c.Text.from(&"hi")?
    not text.pointer().is_null()
    c.Long.from(-3).int() == -3
    memory := c.Memory.from(&[c.ULong.from(7)])
    memory.get().u64() == 7
}
```
