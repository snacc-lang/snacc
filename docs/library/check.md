# std.check

Use this to write a [check of your own](../tools/checks.md#checks-of-your-own) for a package: it has what a check sees and reports. `check.Allow` silences a finding.

## A file
A `check.Module` has the `path`, `text` and `nodes` of a file, and these methods:

| Method | Gives |
|---|---|
| `source` | the text of a node |
| `all` | the nodes of a kind |
| `calls` | the nodes that call a name |
| `parts` | the direct children of a node |
| `found` | a finding about a node. `try` on it adds what to write instead |

```test
use std.check

test "a module" {
    nodes := [
        check.Node(check.Name, 5, 6, Some(1), Some("a"))
        check.Node(check.Call, 0, 7, name = Some("show"))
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
`snacc check` calls `judged`: it passes the files to your rules as JSON and returns their findings as JSON.

```test
use std.check

none := (_m: &check.Module) -> List(check.Finding) { [] }

test "nothing found" { check.judged(&[none], "[]") == "[]" }
```
