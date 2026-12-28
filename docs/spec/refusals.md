# Refusals and stops

A refused program does not run. The codes never change meaning. A refusal says what is wrong and where, then why, one step further in for each reason behind a reason, and then how the line can be written instead:

```refused
main.sn:4:7: l cannot be lent as a &var while it is lent [loan.busy]
  4 |     l.push!(r.copy())
    |       ^^^^^
  lent here
    3 |     r = &l[0]
      |         ^^^^^
      |     ^ r can point at it from then on
```

A reason on a line that is already shown is one more mark below it. The compiler then ends with 1.

| Code | Refused because |
|---|---|
| `text.escape` | an escape does not exist |
| `text.number` | a number is badly written |
| `text.number_size` | a number does not fit its type |
| `text.character` | a character is not one byte |
| `text.unclosed` | a text does not end on its line |
| `text.brace` | a `}` in a text has no `\` |
| `text.symbol` | a symbol has no meaning |
| `grammar.expected` | something else has to come here |
| `grammar.value` | a value is missing |
| `grammar.type` | a type is missing |
| `grammar.pattern` | this cannot be a pattern |
| `grammar.file` | only definitions stand in a file, and a test stands nowhere else |
| `grammar.place` | this cannot be changed or lent, since it is not a place |
| `operator.and_or` | `and` and `or` are mixed |
| `operator.chain` | two comparisons follow each other |
| `operator.remainder` | `%` is mixed with `*`, `/` or `%` |
| `group.order` | an unnamed part follows a named one |
| `group.twice` | a part is given twice |
| `name.case` | a name has the wrong casing |
| `name.mark` | a `!` is missing or not deserved |
| `name.twice` | the name is already visible, or a file has two tests of one name |
| `name.unknown` | nothing has this name |
| `name.private` | the name is private to another file |
| `name.circle` | a value is defined by itself |
| `rule.wrong` | the two sides of a rule can differ, or could not be proved equal |
| `use.unknown` | there is no such file |
| `type.mismatch` | another type is needed |
| `type.unclear` | the type cannot be worked out |
| `type.count` | the number of type parameters is wrong |
| `type.interface` | the type does not fit the interface, or an interface that speaks of `Self` is used with `any` |
| `type.equal` | the type cannot be compared |
| `type.growing` | a function or type uses itself with ever larger types, so there is no last one |
| `part.unknown` | the value has no such part or function |
| `call.count` | a value is missing or too many are given |
| `call.name` | no parameter has this name |
| `call.function` | this is not a function |
| `pattern.count` | the number of parts is wrong |
| `pattern.names` | patterns joined with `\|` bind different names |
| `pattern.may_fail` | the pattern may not fit and there is no `else` |
| `choose.missing` | a case is not covered |
| `choose.never` | a choice or an `else` can never be reached |
| `arm.nowhere` | an arm gives a value in a block that has none |
| `block.value` | no value is given when no arm holds |
| `line.unused` | a value is not used |
| `line.never` | the line can never run |
| `loop.outside` | `break` or `continue` outside a loop |
| `pass.type` | `?` does not fit the value or the function |
| `change.fixed` | the name is not a `var` |
| `move.used` | the value has moved away |
| `move.part` | a value cannot move out of a part, from behind a reference, or into the test of a choice that may still fail |
| `loan.busy` | the name is lent |
| `loan.outlives` | the reference would outlive what it points at |
| `loan.behind` | a reference would go behind a `&var` or into an `any` |
| `loan.inside` | a `&var` would be a part, an item or a `T` |

A running program can stop. It never carries on with a wrong answer.

| Code | Stops because |
|---|---|
| `number.overflow` | a result does not fit |
| `number.zero` | something was divided by zero |
| `number.shift` | a shift is outside 0 to 63 |
| `list.outside` | an item or part is outside the list or text |
| `stop` | the program called `stop` |
| `memory` | there is no memory left |
