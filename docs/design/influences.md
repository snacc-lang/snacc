# Where it comes from

Little in snacc is new. This is what we took, and what we changed.

| From | What | Different here |
|---|---|---|
| Rust | ownership, borrowing, `Option`, `Result`, `?`, matches that cover every case | no lifetimes in signatures, `&mut` is never inside a value, no macros |
| Zig | the same language while compiling, `+%`, a compiler that makes programs for every target out of the box | generic code is checked once, and reflection needs no fixed set of `@` names |
| Jai, Odin | `name: type = value` and `name := value` | functions, types, fields and parameters have that form too |
| Raku | `condition => value` leaves the block it stands in, like `when` | |
| Austral | access to the outside as a value that nobody can forge | lending does the work, and there are no linear types to learn |
| Go | a formatter that comes with the language, tasks that wait without `async`, one binary | tasks belong to a loop, and end with it |
| Ruby, Julia | `!` for a method that changes something | the compiler asks for it |
| Elm, Rust | messages that say what to write instead | a suite writes each of these lines and compiles it |
| Hypothesis | tests with values by chance, made smaller when one fails | part of `std` |
| C++26 | attributes that are values | |
| RE2 | regular expressions in linear time | |
| git, Nix, Zig | a package is known by the hash of its content | |

The library follows RFCs and published algorithms, and names them where they are used. What was taken from others as code is in `THIRD-PARTY`.
