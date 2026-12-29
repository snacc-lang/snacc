# std.numbers

```test
use std.numbers

test "one of them" {
    numbers.min(2, 3) == 2
    numbers.max(2.5, 1.0) == 2.5
    numbers.clamp(12, 0, 9) == 9
}
test "integers" {
    numbers.abs(-3) == 3
    numbers.pow(2, 10) == 1024
    numbers.gcd(12, 18) == 6
}
test "what may not fit" {
    numbers.add(u8(200), u8(50)) == Some(250)
    numbers.add(u8(200), u8(100)) == None
    numbers.sub(u8(1), u8(2)) == None
    numbers.mul(int.max(), 2) == None
}
test "other bases" {
    numbers.print(255, 16) == "ff"
    numbers.parse("FF", 16) == Some(255)
    bits: Option(u8) = numbers.parse("100000000", 2)
    bits == None
}
```
