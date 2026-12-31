# std.check
What a [check of a package](../checks.md#checks-of-your-own) sees and says, and `check.Allow`, which silences a finding.

## A file
A `check.Module` has the `path`, the `text` and the `nodes` of a file. `source` is what is written at a node, `all` the nodes of a kind, `calls` those that call a name, `parts` what stands directly in one, and `found` a finding about one. `try` adds what to write instead.

```test
use std.check

test "a module" {
    nodes := [
        check.Node(check.Name, 5, 6, 1, "a")
        check.Node(check.Call, 0, 7, -1, "show")
    ]
    m := check.Module("main.sn", "show(a)", nodes)
    m.all(check.Name) == [0]
    m.calls("show") == [1]
    m.parts(1) == [0]
    m.source(0) == "a"
    found := m.found(0, "a short name").try("say what it is", "answer")
    found.from == 5 and found.help is Some(_)
}
```

## Running one
`judged` is what `snacc check` calls: it gives the files as JSON to the rules, and their findings back as JSON.

```test
use std.check

none := (_m: &check.Module) -> List(check.Finding) { [] }

test "nothing found" { check.judged(&[none], "[]") == "[]" }
```
