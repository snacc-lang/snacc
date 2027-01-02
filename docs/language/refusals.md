# Refusals and panics

A refusal is a compile error: the program doesn't run. A panic stops a running program. Refusals, and the panics of the language, have a code that never changes its meaning. `panic` only says your message, as some checks of the library do.

A refusal says what is wrong and where, then why (one step further in for each reason behind a reason), and then how you can write the line instead:

```refused
main.sn:3:8: cannot borrow `xs` while it is borrowed [borrow.value.busy]
  3 |     xs.push(3)
    |        ^^^^
  borrowed here
    2 |     r := &xs[0]
      |          ^^^^^^
      |     ^ `r` may hold the borrow
  `r` is used later
    4 |     r.copy()
      |       ^^^^
  try: take the value
    2 |     r := xs[0]
```

A reason on a line that is already shown is one more mark below it. The compiler then exits with 1.

After a mistake the compiler goes on: with the next file when it can't read one, and with the next function or test when it can read all of them. So one function gives one refusal, and so does a name that is defined twice. A mistake in a type ends the run, and it stops at ten.

## Codes
A code goes from the subject to the problem: `area.subject.problem`.

| Command | Shows |
|---|---|
| `snacc explain` | all codes |
| `snacc explain borrow` | those of one area |
| `snacc explain borrow.value.busy` | a program that gives this one |

The texts are also here:

| Page | About |
|---|---|
| [block](../../compiler/check/codes/block.md) | Blocks |
| [borrow](../../compiler/check/codes/borrow.md) | Borrowing and dropping |
| [call](../../compiler/check/codes/call.md) | Calls and fields |
| [change](../../compiler/check/codes/change.md) | Changing and moving |
| [checks/cost](../../compiler/check/codes/checks/cost.md) | Costs |
| [checks/docs](../../compiler/check/codes/checks/docs.md) | Documentation |
| [checks/hand](../../compiler/check/codes/checks/hand.md) | Written by hand |
| [checks/limits](../../compiler/check/codes/checks/limits.md) | Limits |
| [checks/plain](../../compiler/check/codes/checks/plain.md) | Plainer forms |
| [checks/risk](../../compiler/check/codes/checks/risk.md) | Risks |
| [checks/rules](../../compiler/check/codes/checks/rules.md) | Checks of the package |
| [checks/suspect](../../compiler/check/codes/checks/suspect.md) | Suspect code |
| [checks/suspect/numbers](../../compiler/check/codes/checks/suspect/numbers.md) | Suspect numbers |
| [checks/unused](../../compiler/check/codes/checks/unused.md) | Unused things |
| [grammar/definitions](../../compiler/check/codes/grammar/definitions.md) | How definitions are written |
| [grammar/types](../../compiler/check/codes/grammar/types.md) | How types are written |
| [grammar/values](../../compiler/check/codes/grammar/values.md) | How values are written |
| [lexer](../../compiler/check/codes/lexer.md) | Characters and words |
| [machine](../../compiler/check/codes/machine.md) | C and the machine |
| [module](../../compiler/check/codes/module.md) | Modules and packages |
| [name](../../compiler/check/codes/name.md) | Names |
| [pattern](../../compiler/check/codes/pattern.md) | Patterns and matches |
| [type/interfaces](../../compiler/check/codes/type/interfaces.md) | Interfaces |
| [type/lists](../../compiler/check/codes/type/lists.md) | Lists, arrays and lanes |
| [type/parameters](../../compiler/check/codes/type/parameters.md) | Type parameters and interfaces |
| [type/values](../../compiler/check/codes/type/values.md) | Types of values |

## Panics
A panic is for a mistake that shows only at run time. It prints the code and the calls that led there, and exits with 101. [core](../library/core.md#when-a-program-panics) shows what that looks like, and [panics](../../compiler/check/codes/panic.md) lists the codes.
