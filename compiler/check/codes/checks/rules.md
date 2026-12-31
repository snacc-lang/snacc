# Checks of the package
What a rule is stands in [checks](../../../../docs/tools/checks.md#checks-of-your-own).

## `rules.shape`
```
use std.check
@check.Rule("hidden", "nothing")
hidden := (_m: &check.Module) -> List(check.Finding) { [] }
main := () { _ = hidden }
```
