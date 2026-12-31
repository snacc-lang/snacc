# std.floats

Powers, logarithms and trigonometry for `f64` and `f32`. After `use std.floats` you call them on the number. The basic methods are in [core](../core.md).

```
use std.floats

Point := (x: f64, y: f64)
far := (a: Point, b: Point) -> f64 { (a.x - b.x).hypot(a.y - b.y) }
turned := (p: Point, by: f64) -> Point { Point(p.x * by.cos() - p.y * by.sin(), p.x * by.sin() + p.y * by.cos()) }
```

| Function | Gives |
|---|---|
| `floats.pi`, `floats.e` | the closest `f64` |
| `x.exp()`, `x.ln()`, `x.log(base)` | `e` to the power `x`; the logarithm to base `e`, and to any base |
| `x.pow(y)`, `x.cbrt()` | `x` to the power `y`; the cube root. `x.sqrt()` needs no `use` |
| `x.sin()`, `x.cos()`, `x.tan()` | of an angle in radians: a full turn is `2.0 * floats.pi` |
| `x.asin()`, `x.acos()`, `x.atan()` | the inverses |
| `y.atan2(x)` | the angle of the point `(x, y)`, in all four quadrants |
| `x.sinh()`, `x.cosh()`, `x.tanh()` | the hyperbolic functions |
| `x.hypot(y)` | the hypotenuse, without overflowing when a square would |
| `x.rem(by)` | the remainder of `x / by`, exact, with the sign of `x` |

A result that doesn't exist is NaN, never a panic, as with the operators: `(-1.0).ln()`, `2.0.asin()`.

## Precision

**Every machine gives the same bits**, at compile time with `@` too, because only `+ - * /` and square root are used from the processor.

An `f64` result is within 0.9 units in the last place of the exact value, and within 1.7 for `sinh`, `cosh` and `tanh`. An `f32` is computed as an `f64`, so you get the nearest `f32`, or its neighbor when the value is close to halfway.

## Example

```test
use std.floats
use std.sort

test "powers and logarithms" {
    floats.e.ln() == 1.0
    0.0.exp() == 1.0
    8.0.log(2.0).fixed(6) == "3.000000"
    2.0.pow(0.5).fixed(6) == "1.414214"
    27.0.cbrt() == 3.0
}
test "angles, in radians" {
    (floats.pi / 6.0).sin().fixed(6) == "0.500000"
    0.0.cos() == 1.0
    (floats.pi / 4.0).tan().fixed(6) == "1.000000"
    1.0.asin().fixed(6) == "1.570796"
    1.0.acos() == 0.0
    1.0.atan().fixed(6) == "0.785398"
    // The angle of the point (-1, 1).
    1.0.atan2(-1.0).fixed(6) == "2.356194"
    3.0.hypot(4.0) == 5.0
}
test "hyperbolic" {
    0.0.sinh() == 0.0
    0.0.cosh() == 1.0
    1.0.tanh().fixed(6) == "0.761594"
}
test "remainder" { 7.5.rem(2.0) == 1.5 }
test "total order" {
    all := [2.0, f64.nan(), -1.0]
    all.sorted_by((a, b) { a.total_cmp(b) < 0 }).str() == "[-1.0, 2.0, nan]"
    (-0.0).total_cmp(&0.0) == -1
}
test "f32" {
    half: f32 = 0.5
    half.asin().fixed(4) == "0.5236"
}
```
