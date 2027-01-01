# What is known of a value's bits

A register has 64 bits or more, and most values have fewer. Code is often shorter when it takes the rest for 0, and wrong on the day when it is not. So this page says what is known, and whoever makes a value keeps to it.

## In the middle form and in registers
| Value | Its word | Above the word |
|---|---|---|
| `int`, `u64`, an address | all 64 bits | |
| `i8`, `i16`, `i32` | extended by its sign | |
| `u8`, `u16`, `u32` | extended by zeros | |
| `bool`, the tag of an `Option` | 0 or 1, the number of the variant | |
| `f32` | its 32 bits, with zeros above | nothing is known |
| `f64` | all 64 bits | nothing is known |
| lanes of 16 or 32 bytes | | all of them are defined |
| lanes of 16 bytes on a CPU with 32 | | nothing is known above them |
| `Simd` of fewer than 8 bytes | its lanes, and anything above them | nothing is known |
| `leading` and `trailing` of 0 | nothing is known | |

"Above the word" is about a register for floats, which is where such a value may stand, and integers too when lanes take them.

Two values that are packed into one word are put together with an `or`. That is why a small one must have zeros above it, and why a `Simd` that is packed is cut first.

An instruction for lanes works on all of its register. One that turns or reckons with a single float leaves the bits above it, or takes them from the register it writes to. So a value of 32 bits is made with one that clears bits 32 to 63, or in a register that was cleared.

## In memory
A value has as many bytes as its type, and what stands beside it is another value. So it is read and written with its own size. Loads for float registers have 4 or 8 bytes, and a smaller one goes by way of an integer register.

## Between C and here
| | SysV on x86-64 | AArch64 | Windows |
|---|---|---|---|
| a small integer, given or taken | nothing is known above it | nothing is known above it, and Apple's extends arguments to 32 bits | nothing is known above it |
| `bool` | one byte, 0 or 1 | the same | the same |
| `f32`, given or taken | nothing is known above it | nothing is known above it | nothing is known above it |

So both directions are cut to the type: the result of a C function right behind the call, and the arguments of a function that C calls where it is entered. What goes to C is extended already, which every one of them allows. `raw.foreign` has no types and gives the whole word, which the files in `library/std/os/` cut themselves.

## The guard
With [`--guard`](../language/raw.md#--guard), a program has new memory filled with rubbish, and so are the bits that are not known:

- above the word of each register for floats, as soon as it is written
- the registers for floats that hold nothing between two operations, and the one a result goes to, in front of an operation
- above a small result of a C function

Behind each operation that gives an `f32`, the program also looks at the upper half of its word, and ends when something is there. Most programs never use that half, so rubbish alone would not show.

A program that took one of these for 0 then goes wrong at once, and the suite and `--smith` build every program that way. This is `compiler/machine/rubbish.sn`. WebAssembly has no such bits, since its values have types. Without the option nothing is filled, and `--verify` leaves the program as it is.
