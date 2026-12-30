# std.testing.chance

```test
use std.testing.chance

test "the simplest value that fails" {
    chance.counterexample((xs: &List(int)) { xs.len() < 3 }) == Some([0, 0, 0])
    chance.counterexample((n: &u64) { n == n }) == None
}
```
