# std.crypto.constant

How long a program takes tells others about its secrets, when a branch or a place in memory depends on one. `std.crypto.constant` has what is needed instead, for those who write such code themselves. Numbers that should not even get into a condition by accident stand in a [`Secret`](secret.md).

A `Choice` is a yes or no that no `if` takes. It is made by comparing, and only `reveal()` turns it into a `bool`. Whoever branches on that shows it, so it is for what is public anyway, such as whether a message was genuine.

| Function | Gives |
|---|---|
| `equal(a, b)`, `less(a, b)`, `zero(n)` | a `Choice`, for integers of one type |
| `equal_bytes(&a, &b)`, `zero_bytes(&a)` | the same for a `List(u8)`. Two of different lengths are not equal, and that shows |
| `less_bytes(&a, &b)` | the same, as numbers whose first byte is the highest. Different lengths panic |
| `Choice.of(yes)` | a `Choice` of a `bool` that is public |
| `one.and(&other)`, `or`, `xor`, `one.not()` | a `Choice` |
| `select(&choice, a, b)` | `a` when it holds, else `b` |
| `swap(&choice, &mut a, &mut b)` | exchanges two integers when it holds |
| `select_bytes(&choice, &a, &b)` | the same for two `List(u8)` of one length. Two lengths panic |
| `select_item(&table, index)` | the item with a secret number. It reads the whole table, and gives 0 when there is none |
| `wipe(&mut n)`, `wipe_bytes(&mut bytes)` | writes zeros that the compiler does not leave out |

`wipe` reaches the value that it is given, and no copy. Registers, the stack, and the old memory of a list that grew keep theirs. What `std.crypto` makes of a secret in memory of its own is wiped before that is free again. The suite looks for it in all that a program has but its stack.

## Example

```test
use std.crypto.constant

test "choices" {
    genuine := constant.equal_bytes(&"code".bytes(), &"code".bytes())
    fresh := constant.less(5, 60)
    genuine.and(&fresh).reveal()
    // Written out it says nothing.
    genuine.str() == "Choice"
    constant.zero(0).or(&constant.Choice.of(False)).reveal()
    constant.equal(3, 4).not().xor(&constant.zero_bytes(&[1])).reveal()
    constant.less_bytes(&[1, 9], &[2, 0]).reveal()
}
test "without a branch" {
    longer := constant.less(3, 7)
    constant.select(&longer, 7, 3) == 7
    mut a := 1
    mut b := 2
    constant.swap(&longer, &mut a, &mut b)
    a == 2 and b == 1
    constant.select_bytes(&longer, &[1, 2], &[3, 4]) == [1, 2]
    constant.select_item(&[10, 20, 30], 2) == 30
}
test "zeros in the end" {
    mut key := "secret".bytes()
    mut number := 7
    constant.wipe_bytes(&mut key)
    constant.wipe(&mut number)
    key == [0, 0, 0, 0, 0, 0] and number == 0
}
```
