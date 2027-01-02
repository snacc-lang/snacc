# Checks

`snacc check` reports errors, and then findings in code that compiles but deserves a look. `run`, `build` and `test` never show findings, so a half-written program still runs.

```refused
main.sn:3:5: note: `sum` is written twice [plain.assign]
  3 |     sum = sum + n
    |     ^^^^^^^^^^^^^
  try: use `+=`
    3 |     sum += n
```

Each check has a layer and a name, such as `plain.assign`, and the layer sets how much it matters:

| Layer | Finds | Level |
|---|---|---|
| [`unused`](checks/all.md#unused) | what nobody needs | warn |
| [`suspect`](checks/all.md#suspect) | what is allowed, and most likely a mistake | warn |
| [`cost`](checks/all.md#cost) | what costs more than it has to | note |
| [`plain`](checks/all.md#plain) | what a shorter form says as well | note |
| [`risk`](checks/all.md#risk) | what a careful program does not do | off |
| [`docs`](checks/all.md#docs) | what nobody explained | off |
| [`limits`](checks/all.md#limits) | what is larger than it should be | warn |
| [`rules`](checks/all.md#rules) | what the package checks itself | |

A check of `rules` sets its own level. With a `warn`, `snacc check` exits with 1. With only notes it exits with 0, unless you pass `--strict`. What is `off` is not reported.

[All checks](checks/all.md) lists each one.

## Choosing

A package says in its `package.sn` what it wants. `all` sets the level of a layer, which each of its checks without a level of its own follows:

```parts
use std.package

checks := package.Checks(
    cost = package.Cost(all = package.Warn, text = package.Off)
    risk = package.Risk(panic = package.Note)
    limits = package.Limits(file = 500, parameters = 8)
)
```

| Command | Does |
|---|---|
| `snacc check --list` | lists all checks with their levels, as `package.sn` has them |
| `snacc check --only cost` | only this layer, or one check: `--only cost.copy`. One that is off then reports notes |
| `snacc check --set cost.copy=off` | changes one for this run |
| `snacc check --fix` | [writes what is certain](#fixing). With `--only`, just for those |
| `snacc check --strict` | also exits with 1 for a note, for CI |

## Fixing

`--fix` only writes what keeps the meaning of a finished program: repairs of errors, and once there are none, findings that change nothing that runs. What it wrote is checked before it is saved: a fix that would leave more errors than there were is not written, and named. An unused name is left alone, since the next line may use it: `--only unused` takes those away, and an editor offers each. After an update of snacc it also writes the new names of the library.

## Exceptions

When a finding is intended, say so on the definition around it, with the reason:

```parts
use std.check

@check.Allow("plain.identity", "the table reads better with all three")
offsets := [base + 0, base + 1, base + 2]
```

It goes on a function, method, value, type or test, and covers everything inside. An exception that no longer silences anything is a finding itself, `unused.allow`.

## Checks of your own

A package can add checks: public functions marked `@check.Rule`, with a name and what they find. Each gets a file as a [`check.Module`](../library/check.md), with its text and every written node with its kind, name and type, and returns what it found. Put them in `checks.sn` at the root of the package, which `check` always includes, or in a file your program uses.

```parts
use std.check

@check.Rule("todo", "a name that is `todo`")
pub todo := (m: &check.Module) -> List(check.Finding) {
    mut out: List(check.Finding) = []
    for node in m.all(check.Name) {
        if m.source(node) == "todo" {
            out.push(m.found(node, "`todo` is left").try("say what it is", "done"))
        }
    }
    out
}
```

Its findings are `rules.todo`, and all of the above works for them: `--only`, `--set rules.todo=off`, `--list`, `--fix` for a certain suggestion, and `check.Allow`. The third argument of `Rule` is its level, `package.Warn` by default. `rules = package.Rules(all = package.Off)` in `package.sn` overrides it.

Rules run [while compiling](../language/compile.md), so they cannot read, open or start anything, and one that does not finish is refused. A panic in one is an error of the check.
