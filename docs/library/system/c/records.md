# Records of C, in std.c

How a C `struct` or `union` is written for [`std.c`](../c.md). A record is laid out in the order of its fields, as the C compiler of the system does it. The attributes below say what C says with words of its own.

| In C | In snacc |
|---|---|
| `struct { char name[8]; }` | a field `name: Array(u8, 8)` |
| `struct { double d; }` | `@c.Struct` in front: a record with one field is else passed as that field |
| `union { int fd; void *at; }` | `@c.Union Data := At(c.Pointer(u8)) \| Fd(i32)` |
| `unsigned a : 3;` | `@c.Bits(3) a: u32` |
| `__attribute__((packed))`, `#pragma pack(1)` | `@c.Packed(1)` in front |
| `__attribute__((aligned(16)))`, `alignas(16)` | `@c.Align(16)` in front of the record or of a field |
| `char rest[];` | a last field `rest: Array(u8, 0)` |
| an opaque `struct db;` | a type of your own, used only behind `c.Pointer` |

## Arrays
C keeps an array in a record by value, and so does `Array`. As a parameter an array of C is an address, so declare a `c.Pointer` there.

## Unions
A union is a type with variants, each of which holds one value. C keeps all of them in the same place. Writing one lays out its value and sets the rest of the union to 0.

**C does not say which variant is there, so a union is read as its first one.** The first variant therefore has to cover all of the union with no byte of padding, or the declaration is refused. This holds also for a union that is only in memory. Where no member of the header does that, put an array in front, as `Bytes(Array(u8, 16))`. The array changes how the union is passed by value when all other members are floats, so take `Array(f32, n)` or `Array(f64, n)` then.

`c.cast(&value)` gives the bytes of a value as another type, which reads another member of a union. It panics when the other type takes more bytes.

```parts
@c.Union
Data := Wide(u64) | Small(i32) | Real(f32)

low := (data: Data) -> i32 { c.cast(&data) }
```

## Bit fields
`@c.Bits(n)` stands in front of a field of an integer type, a `bool`, or a record around one, as an enum is. The width is written as a number. Writing a value that does not fit in it panics, where C would cut it off. `@c.Bits(0)` is the field without a name that C writes as `: 0`: it ends a unit and holds nothing. Give any other unnamed field a name of its own.

Microsoft places bit fields in another way than gcc, and its `#pragma pack` leaves what `@c.Align` asked for, in the record or in what is in it. `std.c` follows the system that the program is for, on Windows the compiler of Microsoft.

## Packed and aligned
`@c.Packed(n)` aligns no field to more than `n`, as `#pragma pack(n)` does. `@c.Align(n)` on a record or a field raises it. Both take a power of two. On x86-64 Linux, gcc and clang disagree on how some packed records are passed by value: those with an array of records, bit fields or a raised record at an odd place. snacc does what gcc does, so pass these by `c.Pointer` to a library that clang built. A record that asks for more than 16 bytes can't be passed by value, only by `c.Pointer`, and `c.Memory` can't hold it: let C allocate it.

## Flexible arrays
`data: Array(u8, 0)` as the last field takes no room. Pass such a record by `c.Pointer`: C compilers disagree on how to pass it by value, so no call takes it. `c.Memory.new(more = n)` leaves `n` bytes behind the record for it, and `pointer.tail()` is where it begins.

## What C has and snacc has not
- `long double`, and `_Complex`: no type of snacc is like them.
- `__int128`: a record of two `u64`, the first with `@c.Align(16)`, is passed as one is on x86-64 and arm64, but not on Windows.
- Vector types, `va_list` and functions of another calling convention.

## Example
```test
use std.c
use std.process

@c.Union
Data := Wide(u64) | Small(i32)
@c.Packed(1)
Tight := (kind: u8, size: u32)
Flags := (@c.Bits(3) low: u32, @c.Bits(5) high: u32, on: bool)
Message := (length: i32, text: Array(u8, 0))

stride(T) := (_: &T) -> int {
    memory: c.Memory(T) = c.Memory.new(2)
    memory.pointer().at(1).address - memory.pointer().address
}

test "packed has no padding" { stride(&Tight(1, 2)) == 5 }
test "a union is as wide as its widest" {
    stride(&Data.Small(1)) == 8
    data := Data.Small(-1)
    memory := c.Memory.from(&[data])
    memory.get() == Data.Wide(4_294_967_295)
}
test "a union read as another member" {
    value: i32 = c.cast(&Data.Wide(4_294_967_297))
    value == 1
}
test "bit fields" {
    memory := c.Memory.from(&[Flags(5, 17, True)])
    memory.get() == Flags(5, 17, True)
    // For Microsoft a `bool` begins a unit of its own behind bits of a `u32`.
    stride(&Flags(0, 0, False)) == { process.system == "windows" => 8, 4 }
}
test "a flexible array" {
    memory: c.Memory(Message) = c.Memory.new(more = 3)
    first := memory.pointer()
    text: c.Pointer(u8) = first.tail()
    text.address - first.address == 4
}
```

## std.c.place
The one place that says where C puts each member. `std.c` and the compiler both ask it, and you need it only to work out a layout yourself.

```test
use std.c.place
use std.lists

test "a number behind a byte" {
    members := [place.Member(1, 1), place.Member(4, 4)]
    plain := place.place(&members, &place.Rules(False, 0, 1, False, False))
    (plain.spots.map((spot) { spot.at }), plain.size) == ([0, 4], 8)
    packed := place.place(&members, &place.Rules(False, 1, 1, False, False))
    packed.size == 5
}
```
