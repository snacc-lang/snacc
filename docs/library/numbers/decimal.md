# std.decimal

Exact conversion between floats and text, working on the raw bits of a float. For everyday use, `x.str()`, `x.fixed(n)` and `f64.parse(&t)` from [core](../core.md) are enough. Reach for this module when you have or want the bits, for `f64` or `f32`. For decimal arithmetic, see [`big.Decimal`](big.md#decimals).

| Function | Gives |
|---|---|
| `decimal.parse(src, kind)` | `Option(int)`, the bits of the nearest float, ties to even. `None` if `src` is not a number or too large. `inf`, `-inf` and `nan` are read |
| `decimal.print(bits, kind)` | `str`, the fewest digits that read back as the same float |
| `decimal.fixed(bits, kind, places)` | `str` with `places` digits after the point, rounded half to even. A negative `places` panics |

`kind` is `decimal.double` for `f64` or `decimal.single` for `f32`.

## Example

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
