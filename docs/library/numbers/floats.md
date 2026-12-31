# std.floats

What an `f64` and an `f32` can do beyond [the library](../core.md): powers, logarithms and angles. `use std.floats` puts it on the number.

```
use std.floats

Point := (x: f64, y: f64)
far := (a: Point, b: Point) -> f64 { (a.x - b.x).hypot(a.y - b.y) }
turned := (p: Point, by: f64) -> Point { Point(p.x * by.cos() - p.y * by.sin(), p.x * by.sin() + p.y * by.cos()) }
```

| Function | Gives |
|---|---|
| `floats.pi`, `floats.e` | the closest `f64` |
| `x.exp()`, `x.ln()`, `x.log(base)` | `e` to the power of `x`, and the way back for `e` and for any base |
| `x.pow(y)`, `x.cbrt()` | `x` to the power of `y`, and the cube root. The square root is `x.sqrt()`, which needs no `use` |
| `x.sin()`, `x.cos()`, `x.tan()` | of an angle, where a whole turn is `2.0 * floats.pi` |
| `x.asin()`, `x.acos()`, `x.atan()` | the angle back |
| `y.atan2(x)` | the angle of the point `(x, y)`, in all four quarters |
| `x.sinh()`, `x.cosh()`, `x.tanh()` | the same for the hyperbola |
| `x.hypot(y)` | the long side of a right triangle, also where a square would be too large |
| `x.rem(by)` | what is left of `x / by`, exact and with the sign of `x` |

**Every machine gives the same bits**, and `@` gives them too. Nothing here asks the system or the processor for more than `+ - * /` and a root.

An `f64` is at most 0.9 units in the last place away from the exact value, and at most 1.7 for `sinh`, `cosh` and `tanh`. An `f32` is worked out as an `f64`, so it is the nearest one or next to a tie.

What has no answer is a NaN and never a panic, as for the operators: `(-1.0).ln()`, `2.0.asin()`.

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
