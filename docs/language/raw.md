# raw

`raw` reads and writes memory by its address. **The compiler checks nothing here**, so follow the rules below. [`--guard`](#--guard) finds most violations. Ordinary code needs none of this.

Only a file that [may](../library/system/c.md#who-may) use it can name it. The files of a program never may: put such code into a package of its own, which the program lists with `raw = True`.

## Functions
| Name | Does |
|---|---|
| `raw.address(&x)` | the address of `x`, an `int` |
| `raw.word(at)`, `raw.byte(at)` | reads 8 bytes, or one |
| `raw.put(at, n)`, `raw.write(at, value)` | writes 8 bytes, or a value of any type. What was there is not dropped |
| `raw.point(at)`, `raw.read(&x)` | a borrow of what is there, for a name with a type, and the value itself without counting another owner |
| `raw.copy(from, to, count)` | copies bytes that don't overlap |
| `raw.fetch_add(at, n)`, `raw.compare_swap(at, old, new)` | atomic for all threads. Both return what was there before |
| `raw.size_of(&xs)` | the distance from one item of a list to the next |
| `raw.emit(x86, arm, a, b, c, d)` | runs [instructions](#instructions) that are written out |

The first word of a `List` or a `str` says where its items are, the second how many. The third word of a list says how many there is room for. So `raw.word(raw.address(&xs))` is the address of the first item. `c.Pointer` and `c.Memory` of [`std.c`](../library/system/c.md#memory) follow the same rules as `raw`.

A `&` to an `any` is a copy of its [two words](any.md#its-address). So `raw.address(&x)` is refused where `x` is such a `&` itself, also for a `&T` with an `any` for `T`. A name, a field or an item that holds the `any` has an address.

An address can be any number for `raw.word` and `raw.put`. The atomic functions need a multiple of 8.

## Instructions
`raw.emit` takes the bytes of x86-64 and the instruction words of AArch64 for one thing, and runs those of the processor that the program is for. It is for what the language cannot say, such as a port or a control register:

```parts
pub(package)

// `pause`, and `yield` on AArch64.
rest := () { _ = raw.emit([0xF3, 0x90], [0xD503203F], 0, 0, 0, 0) }
```

| | x86-64 | AArch64 |
|---|---|---|
| `a`, `b`, `c`, `d` are in | `rax`, `rdx`, `rcx`, `rdi` | `x0` to `x3` |
| it gives | `rax` | `x0` |
| at most | 16 bytes | 4 words |

Both lists are numbers written out where they stand, and an empty one means that the processor has no such thing. The optimizer reads none of it: a `raw.emit` happens where and as often as it is written, and in order with other calls and writes. The instructions must leave the stack as they found it, and `rbx`, `rbp`, `r12` to `r15`, or `x18` to `x30`. They may change all other registers.

Without an operating system, `raw.entered(trap)` gives the address of a vector table that calls `trap` for every exception and interrupt, as `trap(number, code, at, address) -> int`: 256 gates of 16 bytes for x86-64, the table of `VBAR_EL1` for AArch64. `core` sets one up before `main`, and a program that needs its own loads another with `raw.emit`.

## The rules
### Stay inside one piece
An address is good for the piece of memory it was made from, from its first byte to its last. After a list with five numbers there is something else, or nothing:

```parts
pub(package)

sixth := () -> int {
    xs := [1, 2, 3, 4, 5]
    raw.word(raw.word(raw.address(&xs)) + 40)
}
```

A name in a function has a place of its own too. The next name need not be right after it, or anywhere at all, since the compiler keeps in registers what nobody takes the address of.

### Only while the owner lives
An address keeps nothing alive. The memory is there until its owner is dropped, or moves its items because it grows:

```parts
pub(package)

old := () -> int {
    mut xs := [1, 2]
    at := raw.word(raw.address(&xs))
    for i in 0..100 { xs.push(i) }
    raw.word(at)
}
```

So take an address where you use it, and give the owner a name that lasts until C is done with it.

### Keep one owner
Each piece is freed once, with the size that was asked for. If you read something that owns memory with `raw`, it has two owners, and both free it:

```parts
pub(package)

twice := () {
    xs := [[1, 2]]
    first: &List(int) = raw.point(raw.word(raw.address(&xs)))
    ys := raw.read(first)
    _ = ys
}
```

`copy()` makes a second value. To move one out, write another in its place, as `replace` does.

### Write before you read
New memory holds anything. What you read as a value has to be a valid one of its type: a `bool` is 0 or 1, and a variant has a number that the type has.

```parts
pub(package)

unwritten := () -> int {
    mut xs: List(int) = []
    xs.reserve(4)
    raw.word(raw.word(raw.address(&xs)))
}
```

## What the optimizer assumes
It assumes these things and no more:

- **Nobody reaches a name whose address wasn't taken**, or was only lent to something that can't keep it. An address calculated from that of another name may read an old value, and what it writes may be lost.
- **Only this thread changes memory, unless a step says otherwise.** A loop that only reads a word may read it once, and then never sees what another thread writes. `raw.fetch_add`, `raw.compare_swap` and calls of the system and of C are such steps:

```parts
pub(package)

wait := (at: int) { while raw.word(at) == 0 { } }
wait_right := (at: int) { while raw.fetch_add(at, 0) == 0 { } }
```

- **What nobody reads need not be written.** To wipe a value before it goes away, use `std.crypto.constant`.

It does not assume that a `&mut` is the only way to a place: two that lead there give what was written, in order. Whoever has the borrows may assume it, though, so `raw.point` must not make a second one that others see.

## --guard
`snacc run --guard`, `build --guard` and `test --guard` make a program that checks each use of an address by `raw` before it happens: in your program, its packages, `core` and `std`. A wrong one is a [panic](../../compiler/check/codes/panic.md) that says which piece of memory it is about, where that was allocated, and where it was freed:

```sh
$ snacc run --guard .
panic: read of 8 bytes at offset 40 of a piece of 40 bytes [memory.place.outside]
  low:read.sn:5:13 in sixth
  main.sn:2:53 in main
allocated
  low:read.sn:4:11 in sixth
  main.sn:2:53 in main
```

A trace has the 12 innermost calls.

| It finds | When |
|---|---|
| reading, writing or borrowing outside a piece, or in freed memory | at once |
| freeing twice, with another size, or something that is no piece | at once |
| what C or a wrong borrow wrote into the 16 bytes after a piece, or into a freed one | when the piece is freed or used again, and at the end |
| pieces that nobody freed | when `main` or a test ends by itself. Ordinary code leaks only a cycle: an `Rc` that leads back to itself by way of a [`Shared`](../library/concurrency/tasks.md#tasksshared) |

It can't find these:

- **What C reads and writes itself**, except for the traces above, and memory that C allocated, stacks and constants. All of that is let through.
- **An address that lands in another piece** that is in use.
- **Reading what was never written**. New memory is filled with `0x5A` and freed memory with `0x5D`, so such a value stands out. What a register has above a small value is filled too.
- **Room of a list that holds no item yet.** It belongs to the piece. `c.Memory` has whole words, so up to 7 bytes after a smaller one are let through.
- **What was freed long ago.** Freed memory waits before it is used again, up to 16 MB for each of 16 groups of threads.

How much slower a program gets depends on how much it allocates: sorting a list takes twice as long, the compiler 4 times, and a program that only makes and frees tiny pieces 40 times. A piece takes at least 64 bytes. Without the option a program is the same as ever, byte for byte.

A value evaluated while compiling needs no guard, since an address that is no place of the program is [refused](compile.md) there.
