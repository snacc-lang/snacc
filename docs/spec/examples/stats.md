# std.stats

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
