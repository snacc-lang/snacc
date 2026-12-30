# Refusals and panics

A refused program does not run. The codes never change meaning. A refusal says what is wrong and where, then why, one step further in for each reason behind a reason, and then how the line can be written instead:

```refused
main.sn:4:7: cannot borrow `l` while it is borrowed [borrow.busy]
  4 |     l.push!(r.copy())
    |       ^^^^^
  borrowed here
    3 |     r := &l[0]
      |          ^^^^^
      |     ^ `r` may hold the borrow
```

A reason on a line that is already shown is one more mark below it. The compiler then ends with 1.

After a mistake the compiler goes on: with the next file when it cannot read one, and with the next function or test when it can read all of them. So one function gives one refusal, and a name that is defined twice gives one too. A mistake in a type ends it, and it stops at ten.

| Code | Refused because |
|---|---|
| `lexer.escape` | an escape does not exist |
| `lexer.number` | a number is badly written |
| `lexer.number_size` | a number does not fit its type |
| `lexer.character` | a character is not one byte |
| `lexer.unclosed` | a string does not end on its line |
| `lexer.brace` | a `{` or `}` that is meant as a character has no `\` |
| `lexer.symbol` | a symbol has no meaning |
| `lexer.encoding` | a source has a byte that is no part of a character |
| `grammar.expected` | something else has to come here |
| `grammar.value` | a value is missing |
| `grammar.type` | no type can stand here, or not this one |
| `grammar.pattern` | this cannot be a pattern |
| `grammar.file` | only definitions stand in a file, and a test stands nowhere else |
| `grammar.attribute` | an attribute stands where nothing can read it |
| `grammar.depth` | more than 256 levels stand [inside each other](syntax.md#depth) |
| `grammar.place` | this cannot be changed or borrowed, since it is not a place |
| `operator.and_or` | `and` and `or` are mixed |
| `operator.chain` | two comparisons follow each other |
| `operator.remainder` | `%` is mixed with `*`, `/` or `%` |
| `tuple.order` | an unnamed part follows a named one |
| `tuple.twice` | a part is given twice |
| `name.case` | a name has the wrong casing |
| `name.mark` | a `!` is missing or not deserved |
| `name.twice` | the name is already visible, or a file has two tests of one name |
| `name.unknown` | nothing has this name |
| `name.private` | the name is not `pub`, or only for other modules |
| `name.reserved` | something else than the first parameter of a method is called `self` |
| `name.unused` | a definition, a field, a variant or what an interface asks for starts with `_`, which is for local names that nothing reads |
| `name.shared` | several types have a variant of this name, or a type is called so too: `Shape.Dot` says which |
| `name.circle` | a value is defined by itself |
| `use.unknown` | there is no such file |
| `use.package` | a path into a package, of which others see only its `package.sn` |
| `use.both` | a name is a package and a file |
| `package.plain` | what `package.sn` says of a package is not written out |
| `package.setting` | `package.Build` or `package.Format` has no such setting, or its value is out of range |
| `package.unknown` | there is no package in that directory |
| `package.absent` | a package from an address is not on this machine |
| `package.changed` | the files of a package in the store are not those of its hash |
| `package.missing` | a package uses one that the program does not name |
| `package.twice` | two lines name one package, or one directory |
| `package.circle` | packages use each other in circles |
| `raw.denied` | `raw` in a file that may not reach the machine |
| `parallel.effect` | something with an effect, or a function or `any` that may have one, is used in [parallel](concurrency.md) |
| `main.missing` | a program has no `main` in its first file |
| `type.mismatch` | another type is needed |
| `type.unclear` | the type cannot be worked out |
| `type.count` | the number of type parameters is wrong |
| `type.unsaid` | a type is left out where none is expected |
| `type.interface` | the type does not fit the interface, or `any` is used with an interface that speaks of `Self` or has a function without `self` |
| `type.equal` | the type cannot be compared |
| `type.enum` | the type has no variants |
| `type.hidden` | a test asks for a type that has `drop!` |
| `type.leaves` | a type that only an arm or a round knows is needed outside of it |
| `type.integer` | an integer is needed |
| `type.number` | a number is needed |
| `type.float` | a float is needed, or has no such operator |
| `type.large` | the values of a function take more than 64 MB of the stack |
| `type.growing` | a function or type uses itself with ever larger types, so there is no last one, or a value needs functions that call 500 deep |
| `field.unknown` | the value has no such part or function |
| `field.function` | the name is a function of the value and is not called |
| `call.count` | a value is missing or too many are given |
| `call.name` | no parameter has this name |
| `call.function` | this is not a function |
| `pattern.count` | the number of parts is wrong |
| `pattern.names` | patterns joined with `\|` bind different names |
| `pattern.may_fail` | the pattern may not fit and there is no `else` |
| `match.missing` | a case is not covered |
| `match.large` | whether the arms cover everything takes too long to find out |
| `match.never` | a match or an `else` can never be reached |
| `compile.late` | what stands behind an `@` uses something that is only known when the program runs |
| `compile.failed` | it panics, never ends, or takes too much memory |
| `compile.circle` | it is needed to work itself out |
| `compile.already` | an `@` in front of a value of a file, which is evaluated while compiling anyway |
| `compile.kept` | what came out cannot stand in a program |
| `arm.nowhere` | an arm gives a value in a block that has none |
| `block.value` | no value is given when no arm holds |
| `line.unused` | a value is not used |
| `line.never` | the line can never run |
| `loop.outside` | `break` or `continue` outside a loop |
| `try.type` | `?` does not fit the value or the function |
| `change.fixed` | the name is not a `mut` |
| `change.points` | a name that holds a `&mut` was to point somewhere else |
| `move.used` | the value has moved away |
| `move.borrowed` | a value cannot move out of a part, from behind a reference, or into the test of a match that may still fail |
| `copy.unique` | a type with `drop!` would be copied, or go into an `any` |
| `drop.apart` | a value with `drop!` would be taken apart |
| `drop.call` | `drop!` is called |
| `foreign.library` | a function without a body does not say which library of C has it |
| `foreign.system` | a program for Linux calls C, which is not built yet |
| `foreign.type` | a function of C takes or gives something that C has not |
| `equal.shape` | `==` or `hash` stands alone or away from its type, or is no function that `==` or `hash.of` can call |
| `drop.shape` | `drop!` is not a function of the whole type, or takes or gives something |
| `borrow.busy` | the name is borrowed |
| `borrow.outlives` | the reference would outlive what it points at, or a `drop!` could still look through it |
| `borrow.behind` | a reference would go behind a `&mut` or into an `any` |
| `borrow.inside` | a `&mut` would be a part, an item or a `T` |

`snacc check` also says what is unused, once nothing is wrong, and then ends with 1 too. `run`, `build` and `test` never speak of it, so a half-written program runs.

| Code | Said because |
|---|---|
| `unused.name` | nothing reads a parameter or a local name, which may still get new values, or nothing uses what is not `pub` for others |
| `unused.mut` | a `mut` never changes |
| `unused.return` | `if c { return v }` as a line of a function is the arm `c => v` |
| `unused.use` | nothing in the file needs what a `use` brings |

A local name or a parameter that starts with `_` is left alone. A parameter only counts where nobody else decides on it: not in a function without a name, in one that is handed on as a value, or in a method with the name of one that an interface asks for.

A running program can panic. It never carries on with a wrong answer.

| Code | Stops because |
|---|---|
| `number.overflow` | a result does not fit |
| `number.range` | a number does not fit the type it is made into |
| `number.whole` | a float that is made into an integer is not a whole number that fits |
| `number.zero` | something was divided by zero |
| `number.shift` | a shift is below 0, or as wide as the integer or wider |
| `index.bounds` | an item or part is outside the list or string |
| `variant.other` | `value.@f` is a field of another variant than the value is |
| `panic` | the program called `panic`. What it says then has no code, only the cases of the suite write this one |
| `memory` | there is no memory left |
| `memory.place` | a place was used where there is no memory, which only a mistake in the compiler or in `core` can do |
| `machine.level` | the CPU lacks something of the `--level` that the program was built for |
| `stack` | there are too many calls inside each other: together they took more than the [setting](packages.md#settings) `stack` |
