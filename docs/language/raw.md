# raw

`raw` reaches memory by its address. No check of the compiler stands between such a line and a wrong one, so the rules are here, and [`--guard`](#--guard) finds most of what breaks them. Only a file that [may](../library/system/c.md#who-may) use it can name it. Everything else needs none of this page: there an index is checked and a borrow cannot outlive its owner.

| Name | Does |
|---|---|
| `raw.address(&x)` | the address of `x`, an `int` |
| `raw.word(at)`, `raw.byte(at)` | reads 8 bytes, or one |
| `raw.put(at, n)`, `raw.write(at, value)` | writes 8 bytes, or a value of any type. What stood there is not dropped |
| `raw.point(at)`, `raw.read(&x)` | a borrow of what stands there, for a name with a type, and the value itself without counting another owner |
| `raw.copy(from, to, count)` | bytes that do not overlap |
| `raw.fetch_add(at, n)`, `raw.compare_swap(at, old, new)` | one step for all threads. Both give what stood there before |
| `raw.size_of(&xs)` | how far one item of a list stands behind the one before |

The first word of a `List` or a `str` says where its items are, the second how many, and that of a list how many there is room for in the third: `raw.word(raw.address(&xs))` is the address of the first item. `c.Pointer` and `c.Memory` of [`std.c`](../library/system/c.md#memory) follow the same rules.

## Inside of one piece
An address is good for the piece of memory that it was made from, from its first byte to its last. Behind a list with five numbers something else stands, or nothing:

```parts
pub(package)

sixth := () -> int {
    xs := [1, 2, 3, 4, 5]
    raw.word(raw.word(raw.address(&xs)) + 40)
}
```

A name in a function has a place of its own as well. The next name need not stand behind it, or anywhere at all: the compiler keeps in registers what nobody takes the address of.

## As long as its owner
An address keeps nothing. The piece is there until its owner is dropped, or moves its items because it grows:

```parts
pub(package)

old := () -> int {
    mut xs := [1, 2]
    at := raw.word(raw.address(&xs))
    for i in 0..100 { xs.push!(i) }
    raw.word(at)
}
```

So take an address where it is used, and give the owner a name that lasts until C is done with it.

## One owner
Each piece is given back once, with the size that was asked for. What owns something and was read with `raw` has two owners, and both give it back:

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

## Written before it is read
New memory holds anything. What is read as a value has to be one of its type: a `bool` is 0 or 1, and a variant has a number that the type has.

```parts
pub(package)

unwritten := () -> int {
    mut xs: List(int) = []
    xs.reserve!(4)
    raw.word(raw.word(raw.address(&xs)))
}
```

## What the optimizer believes
There is no more than this:

- **Nobody reaches a name whose address was not taken**, or was only lent to something that cannot keep it. An address worked out from that of another name may read what is old, and what it writes may be lost.
- **Memory changes by this thread, unless a step says otherwise.** A loop that only reads a word may read it once, so it never sees what another thread writes. `raw.fetch_add`, `raw.compare_swap` and calls of the system and of C are such steps:

```parts
pub(package)

wait := (at: int) { while raw.word(at) == 0 { } }
wait_right := (at: int) { while raw.fetch_add(at, 0) == 0 { } }
```

- **What nobody reads need not be written.** To wipe a name before it goes, use `std.crypto.constant`.

It does not believe that a `&mut` is the only way to a place: two that lead there give what is written, in order. Whoever has the borrows may believe it, though, so `raw.point` must not make a second one that others see.

An address can be any number for `raw.word` and `raw.put`. The steps for all threads need a multiple of 8.

## --guard
`snacc run --guard`, `build --guard` and `test --guard` make a program that checks each use of an address by `raw` before it happens, in the program, its packages, `core` and `std`. A wrong one is a [panic](../../compiler/codes/panic.md) that says which piece it is about, where that was allocated, and where it was freed:

```sh
$ snacc run --guard .
panic: read of 8 bytes at offset 40 of a piece of 40 bytes [memory.place.outside]
  main.sn:5:22 in sixth
  main.sn:8:19 in main
allocated
  main.sn:4:11 in sixth
  main.sn:8:19 in main
```

| Finds | When |
|---|---|
| reading, writing or borrowing outside of a piece, or what is freed | at once |
| freeing twice, with another size, or what is no piece | at once |
| what C or a wrong borrow wrote into the 16 bytes behind a piece, or into one that is freed | when the piece is freed or used again, and at the end |
| pieces that nobody freed | when `main` or a test ends by itself. Ordinary code cannot lose any |

What it cannot know:

- **What C reads and writes itself**, but for the traces above, and memory that C allocated, stacks and constants. All of that is let through.
- **An address that lands in another piece** which is in use: it is good there.
- **What was never written.** To know it, every write of a program would have to be noted, not only those of `raw`. New memory is full of `0x5A` and freed memory of `0x5D`, so that such a value is far off and the same in each run.
- **Room of a list that no item stands in yet.** It belongs to the piece. `c.Memory` has whole words, so up to 7 bytes behind a smaller one are let through.
- **What was freed long ago.** Freed memory waits before it is used again, up to 16 MB for each of 16 groups of threads.
- A trace has the 12 innermost calls.

How much longer a program takes depends on how much it allocates: sorting a list 1.2 times, the compiler 4 times, and one that does nothing but make and free tiny pieces 17 times. A piece takes at least 64 bytes. Without the option it is the same as ever, byte for byte. A value that is worked out while compiling needs no guard: an address that is no place of the program is [refused](compile.md) there.
