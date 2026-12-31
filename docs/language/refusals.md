# Refusals and panics

A refused program does not run. The codes never change meaning. A refusal says what is wrong and where, then why, one step further in for each reason behind a reason, and then how the line can be written instead:

```refused
main.sn:3:8: cannot borrow `xs` while it is borrowed [borrow.value.busy]
  3 |     xs.push!(3) // here
    |        ^^^^^
  borrowed here
    2 |     r := &xs[0]
      |          ^^^^^^
      |     ^ `r` may hold the borrow
  `r` is used later
    4 |     r.copy()
      |       ^^^^
```

A reason on a line that is already shown is one more mark below it. The compiler then ends with 1.

After a mistake the compiler goes on: with the next file when it cannot read one, and with the next function or test when it can read all of them. So one function gives one refusal, and a name that is defined twice gives one too. A mistake in a type ends it, and it stops at ten.

## Codes
A code goes from the subject to the problem, `area.subject.problem`, and stays what it is. `snacc explain` lists all of them, `snacc explain borrow` those of one area, and `snacc explain borrow.value.busy` shows a program that gives it. The texts stand here:

| Page | About |
|---|---|
| [block](../../compiler/codes/block.md) | Blocks |
| [borrow](../../compiler/codes/borrow.md) | Borrowing and dropping |
| [call](../../compiler/codes/call.md) | Calls and fields |
| [change](../../compiler/codes/change.md) | Changing and moving |
| [checks/cost](../../compiler/codes/checks/cost.md) | Costs |
| [checks/plain](../../compiler/codes/checks/plain.md) | Plainer forms |
| [checks/risk](../../compiler/codes/checks/risk.md) | Risks |
| [checks/suspect](../../compiler/codes/checks/suspect.md) | Suspect code |
| [checks/unused](../../compiler/codes/checks/unused.md) | Unused things |
| [grammar/definitions](../../compiler/codes/grammar/definitions.md) | How definitions are written |
| [grammar/types](../../compiler/codes/grammar/types.md) | How types are written |
| [grammar/values](../../compiler/codes/grammar/values.md) | How values are written |
| [lexer](../../compiler/codes/lexer.md) | Characters and words |
| [module](../../compiler/codes/module.md) | Modules and packages |
| [name](../../compiler/codes/name.md) | Names |
| [pattern](../../compiler/codes/pattern.md) | Patterns and matches |
| [type/lists](../../compiler/codes/type/lists.md) | Lists, arrays and lanes |
| [type/parameters](../../compiler/codes/type/parameters.md) | Type parameters and interfaces |
| [type/values](../../compiler/codes/type/values.md) | Types of values |

## Panics
A running program can panic. It never carries on with a wrong answer, says the code and the calls that led there, and ends with 101: [panics](../../compiler/codes/panic.md).
