# Statistics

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
