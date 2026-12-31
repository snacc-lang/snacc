# std.stats

`std.stats` works on a `&List(f64)`. A result is an `Option`: `None` when there are too few numbers. A `NaN` among them gives a `NaN`.

| Function | Gives |
|---|---|
| `sum(&all)` | `f64`, with what each addition rounds away put back, so `1e100 + 1 - 1e100` is 1 |
| `mean(&all)`, `median(&all)` | `Option(f64)` |
| `variance(&all, population)`, `stddev(&all, population)` | of a sample, dividing by n-1, as Python and R. `population = True` divides by n |
| `quantile(&all, at)` | the number at `at` from 0 to 1, in a straight line between two, as NumPy and R do by default |
| `quantiles(&all, &at)` | `Option(List(f64))`, several for one sort |
| `correlation(&x, &y)` | Pearson's, `None` when a series never changes |
| `fit(&x, &y)` | `Option((slope: f64, intercept: f64))` of the line with the least squares |

Lists of different length, and an `at` outside of 0 to 1, panic.

## Running
`stats.Running` takes numbers one by one in constant memory: `new()` or `from(&all)`, `push!(x)`, then `len()`, `mean()`, `variance()`, `stddev()`, `min()` and `max()`. `a.merged(&b)` gives what one would hold that saw both, so threads can each count a part.

Random distributions are not here: `std.random` has uniform numbers, shuffles and samples.

## Example

```test
use std.stats

test "of a list" {
    all := [4.0, 1.0, 3.0, 2.0]
    stats.sum(&all) == 10.0 and stats.mean(&all) == Some(2.5) and stats.median(&all) == Some(2.5)
    stats.variance(&[1.0, 3.0]) == Some(2.0)
    stats.stddev(&[1.0, 3.0], population = True) == Some(1.0)
    stats.quantile(&all, 1.0) == Some(4.0)
    stats.quantiles(&all, &[0.0, 0.5]) == Some([1.0, 2.5])
    stats.correlation(&[1.0, 2.0], &[5.0, 3.0]).or(0.0) < -0.99
    stats.fit(&[0.0, 1.0], &[1.0, 3.0]) == Some((slope = 2.0, intercept = 1.0))
}
test "one by one" {
    mut seen := stats.Running.new()
    seen.push!(1.0)
    seen.push!(3.0)
    all := seen.merged(&stats.Running.from(&[5.0]))
    all.len() == 3 and all.mean() == Some(3.0) and all.variance() == Some(4.0)
    all.stddev() == Some(2.0) and all.min() == Some(1.0) and all.max() == Some(5.0)
}
```
