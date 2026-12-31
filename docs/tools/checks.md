# Checks

`snacc check` refuses what is wrong, and then says what is right and still worth a look. There is no second tool for it, and `run`, `build` and `test` never speak of it, so a half-written program runs.

```refused
main.sn:3:5: `sum` is written twice [plain.assign]
  3 |     sum = sum + n // here
    |     ^^^^^^^^^^^^^
  try: use `+=`
    3 |     sum += n // here
```

Each check has a layer and a name, and the layer says how much it matters:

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

A check of `rules` says itself how much it matters. With a `warn`, `snacc check` ends with 1. With only a `note` it ends with 0, unless `--strict` is there. What is `off` says nothing.

## Choosing
A package says in its `package.sn` what it wants. `all` is the level of a layer, and a check that has none of its own follows it:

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
| `snacc check --only cost` | says only what this layer finds, or one check: `--only cost.copy`. One that is off says notes then |
| `snacc check --set cost.copy=off` | changes one for this time |
| `snacc check --fix` | writes what the findings suggest, where that is certain. With `--only` just for those |
| `snacc check --strict` | ends with 1 for a note too, for CI |

## Exceptions
When a finding is meant, the definition around it says so, and why:

```parts
use std.check

@check.Allow("plain.identity", "the table reads better with all three")
offsets := [base + 0, base + 1, base + 2]
```

It goes on a function, a method, a value, a type or a test, and counts for all that is inside. An exception that no longer silences anything is a finding itself, `unused.allow`, so none of them outlives its reason.

[All checks](checks/all.md) has each of them.

## Checks of your own
A package brings checks of its own: public functions behind `@check.Rule`, with a name and what they find. Each gets a file as a [`check.Module`](../library/testing.md#stdcheck), its text and every written node with its kind, name and type, and gives what it found. They stand in `checks.sn` at the root of the package, which `check` always takes, or in a file that the program uses.

```parts
use std.check

@check.Rule("todo", "a name that is `todo`")
pub todo := (m: &check.Module) -> List(check.Finding) {
    mut out: List(check.Finding) = []
    for node in m.all(check.Name) {
        if m.source(node) == "todo" {
            out.push!(m.found(node, "`todo` is left").try("say what it is", "done"))
        }
    }
    out
}
```

Its findings are `rules.todo`, and everything above holds for them: `--only`, `--set rules.todo=off`, `--list`, `--fix` for a suggestion that is no guess, and `check.Allow`. The third thing that `Rule` takes is its level, `package.Warn` when left out, and `rules = package.Rules(all = package.Off)` in `package.sn` goes before it.

They run [while compiling](../language/compile.md), so they can read, open and start nothing, and one that does not end is refused. A panic in one is an error of the check.
