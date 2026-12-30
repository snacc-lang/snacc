# std.floats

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
