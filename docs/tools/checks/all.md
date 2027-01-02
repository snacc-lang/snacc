# All checks

Every check of `snacc check`, by layer. An empty level means the level of its layer, see [checks](../checks.md).

## unused
A local name or parameter that begins with `_` is left alone. A parameter is only reported when nothing else decides it: not in a function without a name, one passed on as a value, or a method named like one an interface asks for.

| Check | Level | Finds |
|---|---|---|
| `unused.name` | | a parameter, local or private definition that nothing uses |
| `unused.mutable` | | a `mut` that never changes |
| `unused.import` | | a `use` that the file does not need |
| `unused.write` | | a value that is replaced before anything reads it |
| `unused.fill` | | a list or map that is filled and never read |
| `unused.raw` | | `raw = True` for a package that does not need it |
| `unused.shadowed` | | a function that a block adds and the type's module has too |
| `unused.allow` | | a `check.Allow` that allows nothing |

## suspect
All of these compile, and nearly always mean something else.

| Check | Level | Finds |
|---|---|---|
| `suspect.same` | | the same value on both sides of an operator |
| `suspect.repeat` | | a condition that was asked before it in the same chain |
| `suspect.covered` | | a condition that an earlier one in the same chain takes all of |
| `suspect.branch` | | two branches that do the same |
| `suspect.always` | | a comparison that always gives the same answer |
| `suspect.contrary` | | conditions that cannot hold together, or that always hold |
| `suspect.once` | | a loop that ends in its first round |
| `suspect.shrink` | | an item taken out of a list in a loop over its indexes |
| `suspect.endless` | | a loop or a function that nothing ends |
| `suspect.empty` | | a range that has nothing in it |
| `suspect.secret` | | a secret that is compared until the first difference, or written as text with the help of a table |
| `suspect.set` | | a place that is set to what it holds |
| `suspect.swap` | | two places that are set to each other, one after the other |
| `suspect.swapped` | | arguments in the order of each other's names |
| `suspect.unnamed` | | a text given by its place to a parameter whose default says something |
| `suspect.zero` | | arithmetic whose result is always zero, or a division by it |
| `suspect.mask` | | a comparison with bits that the mask takes away |
| `suspect.shift` | | a shift by the width of the type or more |
| `suspect.division` | | an integer division that becomes a float afterwards |
| `suspect.widen` | | arithmetic that is made wider after it could overflow |
| `suspect.index` | | an index that is out of bounds for every value |
| `suspect.key` | | a key that a map gets twice |
| `suspect.path` | | an absolute path that is joined behind another |
| `suspect.pointer` | | an address for C that outlives the memory it leads to |
| `suspect.clamp` | | bounds of `clamp` or `min` and `max` in the wrong order |

## cost
The program is right, and does work that nobody needs.

| Check | Level | Finds |
|---|---|---|
| `cost.copy` | | a copy that is only read, or of a value that nobody else has |
| `cost.last` | | a copy of a name that nothing reads afterwards, also one that is sorted |
| `cost.join` | | text that is copied as a whole in each round |
| `cost.shift` | | a list that loses or gets its first item in each round |
| `cost.search` | off | a list that is searched in each round |
| `cost.sort` | | a list that is sorted in each round, or for its first item |
| `cost.twice` | | a map that is asked for the same key twice |
| `cost.filter` | | a list that is built only to count it or to take one item |
| `cost.text` | | text that is built only to compare it or to write it |

`cost.shift` leaves a test alone, where a plain list is often what something faster is compared with.

## plain
Nearly all of these come with what to write instead.

| Check | Level | Finds |
|---|---|---|
| `plain.bool` | | a comparison with `True` or `False`, or branches that give them |
| `plain.negation` | | a `not` in front of a comparison or another `not` |
| `plain.last` | | a `return` in the last line, which gives its value anyway |
| `plain.arm` | | an `if` with a `return`, or in a loop any way out, that an arm says |
| `plain.assign` | | `x = x + y` for `x += y` |
| `plain.text` | | a string that holds nothing but one value |
| `plain.identity` | | arithmetic that changes nothing |
| `plain.function` | | a function that only calls another one |
| `plain.name` | | a name that is only given back on the next line |
| `plain.type` | | a type that the value says already |
| `plain.nested` | | an `if` that is alone in another one |
| `plain.otherwise` | off | an `else` behind a branch that leaves |
| `plain.fallback` | | a match that `or` says |
| `plain.try` | | a match that `?` says |
| `plain.map` | | a match that `map` says |
| `plain.method` | | a function beside a type that takes one first |
| `plain.twice` | | a function that stands somewhere else as well, word by word |
| `plain.extreme` | | a comparison that `numbers.min`, `max` or `clamp` says |
| `plain.loop` | | a loop that a function of the library says |
| `plain.bytes` | | an integer that is put together byte by byte |
| `plain.swap` | | two items of a list that change places through a name |
| `plain.each` | | a loop over the indexes of a list that only reads its items |
| `plain.parens` | | parentheses that change nothing |
| `plain.default` | off | an argument that is the default |
| `plain.skip` | | a `continue` that is the last line of its loop |

## risk
For a program that has to go on, like a server. Tests are left out.

| Check | Level | Finds |
|---|---|---|
| `risk.panic` | | a call of `panic` or `expect` outside of a test |
| `risk.index` | | an index that can be out of bounds |
| `risk.dropped` | | a `Result` that is dropped with `_ =` |
| `risk.float` | | two floats that are compared with `==` |
| `risk.truncate` | | a number that is cut to fewer bits |
| `risk.exit` | | a call of `exit` outside of `main.sn` |
| `risk.error` | | an error that is replaced without a look at it |
| `risk.recursion` | | a function that calls itself |
| `risk.todo` | | a comment that begins with TODO or FIXME |
| `risk.system` | note | a function that takes all of `System` and needs one or two parts of it |

`risk.system` is a warning where `package.sn` shows such a function to others, however much of `System` it needs.

## docs
For a package that others use.

| Check | Level | Finds |
|---|---|---|
| `docs.missing` | | a `pub` definition without a comment |
| `docs.module` | | a file that does not begin with what it is for |

## rules
The checks of the package itself: [checks of your own](../checks.md#checks-of-your-own). `--list` has each under its name.

| Check | Level | Finds |
|---|---|---|
| `rules.shape` | | a rule that cannot be run |

## limits
Each is a number, and 0 is no limit.

| Check | Level | Finds |
|---|---|---|
| `limits.file` | | lines of a file |
| `limits.function` | | lines of a function |
| `limits.parameters` | | parameters of a function |
| `limits.nesting` | | blocks inside each other |
| `limits.branches` | | ways through a function |
| `limits.fields` | | fields of a record |
| `limits.variants` | | variants of a type |
| `limits.lines` | | lines of a block that is an argument |
