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
    numbers.div_ceil(17, 8) == 3
    numbers.round_up(13, 8) == 16
}
test "bits" {
    numbers.count_ones(u8(0b1011)) == 3
    numbers.swap_bytes(u16(0x0102)) == 0x0201
    numbers.mul_wide(u64.max(), 2) == (high = 1, low = u64.max() - 1)
    numbers.leading_zeros(u8(1)) == 7
    numbers.trailing_zeros(8) == 3
    numbers.rotate_left(u8(0x81), 1) == 3
    numbers.rotate_right(u8(3), 1) == 0x81
    numbers.swap_bytes(u16(0x0102)) == 0x0201
    (high, low) := numbers.mul_wide(u64.max(), 2)
    high == 1 and low == u64.max() - 1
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
    mut line: List(u8) = []
    line.push_int!(-12)
    str.from(&line) == "-12"
}
```
