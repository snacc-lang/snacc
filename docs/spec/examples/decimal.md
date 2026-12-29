# std.decimal

```test
use std.decimal

test "a float from its digits, and back" {
    bits := decimal.parse("0.1", decimal.double)?
    f64.from_bits(u64(bits)) == 0.1
    decimal.print(bits, decimal.double) == "0.1"
    decimal.fixed(bits, decimal.double, 3) == "0.100"
    decimal.parse("1x", decimal.double) == None
}
```
