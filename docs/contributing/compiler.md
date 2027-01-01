# How the compiler works

snacc is written in snacc, in `compiler/`. This is the way of a program through it, so that you know where to look:

| Step | Turns | Into | Where |
|---|---|---|---|
| gather | what you asked for | the list of files, with their packages | `compiler/packages/gather.sn`, `compiler/packages/packages.sn` |
| lexer | text | tokens | `compiler/syntax/lexer.sn` |
| parser | tokens | a tree of numbered nodes | `compiler/syntax/parser.sn`, `compiler/syntax/tree.sn` |
| check | the tree | the type of each node, or a refusal | `compiler/check/check.sn` |
| generate | checked functions | steps, and from those the middle form | `compiler/generate/generate.sn`, `compiler/ir/step.sn` |
| passes | the middle form | a faster one | `compiler/ir/form.sn`, `compiler/ir/passes.sn` |
| machine | the middle form | instructions, then an ELF, PE, Mach-O or WebAssembly file | `compiler/machine/x86.sn`, `compiler/machine/arm.sn`, `compiler/machine/machine.sn` |

`compiler/compile.sn` calls these in order. A file `check.sn` has the type and its smallest functions, and the directory `check/` beside it the rest, one file for each concern. `compiler/commands/options.sn` declares the commands and `compiler/commands/make.sn` does what they ask. The commands and `compiler/editor/` use all the others, and none of those uses a command.

You can watch a program on its way: `snacc debug` prints the form of a function after any pass, its machine code, and why a call was written out or not. See [commands](../tools/commands.md#debugging).

## Checking
Types are inferred inside a function and written out at its head, so each body can be checked alone. Bodies are divided among all cores. When something is wrong, the program is checked once more from the top on one core, so that the first mistake is always the same one.

References are checked in the same walk. For each name the checker knows what it has borrowed, and whether it has moved. There is no second analysis later.

A refusal is a value: a code, a place, and a tree of causes, each with a place of its own. `compiler/syntax/refusal.sn` has the type, and one file draws it for the terminal, for editors and as JSON. Each code has a page in `compiler/check/codes/`, which is what `snacc explain` prints.

## The middle form
A function is a list of blocks. A block takes values, works out new ones, and ends in one jump. Each value is given once and never changes, which is what other compilers call SSA. Operations say what they mean, such as "add, and panic on overflow" or "an item of a list". None names a register.

The passes take a form and leave a form. They remove work that was done already, checks that cannot fail, and work in a loop that is the same each round. Some loops become vectorized, and the same arithmetic on two neighbouring words becomes work on two lanes. `snacc build --verify` checks the form behind them, and when it is wrong, says which pass broke it. The suite builds every program that way.

The same form is what runs behind an `@`. `compiler/interpreter/interpreter.sn` interprets it while compiling, so there is no second meaning of the language that could differ. Long calculations run as machine code in a process that may do nothing but compute. For another target than the compiler's it has that target's steps and addresses, and the processor and file of the compiler's system (`machine/executable/wrapped.sn`); what it asks the system is in `library/std/confined.sn`, not in the target's own files.

Generic functions are written once for each set of types, with every value in its real size. A function that nobody calls is not written at all. Where two of one generic function come out as the same machine code, as for types of one layout, the program has it once (`machine/folding.sn`), and a trace names the same places either way.

## Machines and systems
`compiler/machine/target.sn` is the only file that knows which machines there are. `x86/`, `arm/` and `wasm/` pick and write the instructions. Giving out registers, laying out a call and the program is shared, in `compiler/machine/`. What they may take for granted of a value in a register is in [values](values.md). The file is written by [`packages/object`](../../packages/object/README.md), which others can use as well.

What differs between Linux, Windows and macOS is in `std/os/`, one directory for each with the same names. The compiler makes programs for all of them on any of them, without a linker.

## The library inside
`core` and `std` are in the compiler as a constant, already read and checked, and what nearly every program needs of them is compiled too. That is why a small program builds in milliseconds. When you change the library, use `--library library`, which reads the files instead.

A program of `snacc test` runs one test at a time and hands the values of a failed assertion to the compiler, which puts them into words (`library/core/tests/told.sn`). So no such program is compiled with the code for that. The one of `snacc build --tests` has it (`library/core/tests/alone.sn`).

Making this constant is most of the time that the compiler takes to build itself.

## Where to begin
| You want to | Look at |
|---|---|
| change what a refusal says | search its code in `compiler/`, then the case in `tests/cases/` |
| add a check of `snacc check` | `compiler/lint/`, one function for each |
| add a function to `std` | the module, its page in [the library](../library/README.md), and a tested example there |
| find out why a program is slow | `snacc profile cpu`, then `snacc debug why` |
