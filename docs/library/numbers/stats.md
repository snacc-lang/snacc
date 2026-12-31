# std.stats

Mean, spread, quantiles and a linear fit over a `&List(f64)`. Most functions return an `Option`, which is `None` when there are too few numbers. A `NaN` in the input gives a `NaN`.

| Function | Gives |
|---|---|
| `sum(&all)` | `f64`, with compensation for rounding, so `1e100 + 1 - 1e100` is 1 |
| `mean(&all)`, `median(&all)` | `Option(f64)` |
| `variance(&all, population)`, `stddev(&all, population)` | of a sample, dividing by n-1, as Python and R do. `population = True` divides by n |
| `quantile(&all, at)` | the value at `at`, from 0 to 1, interpolating linearly, as NumPy and R do by default |
| `quantiles(&all, &at)` | `Option(List(f64))`, several with one sort |
| `correlation(&x, &y)` | Pearson's, `None` when a series is constant |
| `fit(&x, &y)` | `Option((slope: f64, intercept: f64))` of the least squares line |

Lists of different lengths panic, and so does an `at` outside 0 to 1.

## Running statistics
`stats.Running` takes numbers one at a time in constant memory. Create it with `new()` or `from(&all)`, add with `push!(x)`, and read `len()`, `mean()`, `variance()`, `stddev()`, `min()` and `max()`. `a.merged(&b)` is as if one had seen all the numbers of both, so threads can each take a part.

For random numbers, shuffles and samples, see [std.random](random.md).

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
