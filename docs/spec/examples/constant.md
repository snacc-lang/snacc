# std.crypto.constant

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
    var a := 1
    var b := 2
    constant.swap(&longer, &var a, &var b)
    a == 2 and b == 1
    constant.select_bytes(&longer, &[1, 2], &[3, 4]) == [1, 2]
    constant.select_item(&[10, 20, 30], 2) == 30
}
test "zeros in the end" {
    var key := "secret".bytes()
    var number := 7
    constant.wipe_bytes(&var key)
    constant.wipe(&var number)
    key == [0, 0, 0, 0, 0, 0] and number == 0
}
```
