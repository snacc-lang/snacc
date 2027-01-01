# What C keeps, in std.c

C holds addresses, and no compiler sees how long. These are the cases where that matters, for [`std.c`](../c.md).

## State for a callback
A callback captures nothing. C libraries hand an address through instead, which most call `user data` or `context`. For numbers and records of C that is the pointer of a `c.Memory`. For any other value it is `raw.address`, and the callback gets a borrow back with `raw.point`:

```parts
pub(package)

use std.c

@c.library("sqlite3").named("sqlite3_exec")
run: (
    base: c.Pointer(u8)
    sql: c.Pointer(u8)
    row: (c.Pointer(u8), i32, c.Pointer(c.Pointer(u8)), c.Pointer(c.Pointer(u8))) -> i32
    state: c.Pointer(u8)
    why: c.Pointer(c.Pointer(u8))
) -> i32

row := (
    state: c.Pointer(u8)
    _: i32
    values: c.Pointer(c.Pointer(u8))
    _: c.Pointer(c.Pointer(u8))
) -> i32 {
    rows: &mut List(str) = raw.point(state.address)
    rows.push(c.Text.read(values.read()))
    0
}

pub names := (base: c.Pointer(u8)) -> List(str) {
    sql := c.Text.from(&"select name from users").expect("no 0 in it")
    mut rows: List(str) = []
    _ = run(base, sql.pointer(), row, c.Pointer(raw.address(&rows)), c.Pointer.null())
    rows
}
```

- The type in `raw.point` has to be the one whose address was given. Nothing checks that.
- While C can call back, only the callback uses the value.
- When C calls back later, after the function that gave the state has returned, the value has to live longer than that: keep it in the record that stands for the C object, in a `c.Memory` or a `List` of one item. The items of a list stay where they are when the list moves, and a name does not.

## Functions
A function that C has is never freed, so C can keep it as long as it likes. It has the same address each time, so a library that looks for a function to take it away again finds it.

Declare the same C function a second time, under another name and with a `c.Pointer(u8)` in place of the function, to give it `c.Pointer.null()`.

## Memory and text
| C does | You |
|---|---|
| reads it during the call | give the `c.Memory` or `c.Text` a name, or make it right in the call |
| keeps the address | keep the owner next to what C gave back, in the same record, and end C's use of it in `drop` |
| frees it itself | let C make it, with `malloc` or `strdup` of `c` |
| gives you memory of its own | copy it, `c.Text.read(p)` or `p.read()`, then call what the library has to free it |

An address of something without a name leads nowhere on the next line. `snacc check` finds it, as [`suspect.pointer`](../../../tools/checks/all.md#suspect):

```parts
use std.c

wrong := (name: &str) -> Option(c.Pointer(u8)) {
    at := c.Text.from(name)?.pointer()
    Some(at)
}
```

## Errors and threads
Each thread has its own `errno`. Read it right after the call, before other calls of C.

A panic in a callback ends the program there and then: C gets no chance to clean up. To tell C that something failed, return what the library takes for that, and keep the reason in the state.
