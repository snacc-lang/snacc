# Numbers of any size

`std.big` has integers, exact decimals and fractions that grow as far as they have to. All are values: `+ - *`, `<` and `==` work on them and borrow both sides.

```parts
use std.big

factorial := (n: int) -> big.Int {
    mut out := big.Int.new(1)
    for i in 2..n + 1 { out = out * big.Int.new(i) }
    out
}
```

## Integers
| Function | Gives |
|---|---|
| `Int.new(n)`, `Int.from_u64(n)`, `Int.zero()` | a `big.Int` |
| `Int.parse(&text, base = 10)` | `Option(big.Int)`, of a base from 2 to 36, with a sign; `_` between digits |
| `Int.from_bytes(&bytes)`, `bytes()` | from and to the bytes of its size, the highest first |
| `str`, `print(base)`, `int()`, `float()` | text; `Option(int)`; the nearest `f64` |
| `+ - *`, `/ %` | as for `int`: the quotient is cut towards zero. A zero divisor panics |
| `div_rem(&by)` | `Option((big.Int, big.Int))`, `None` for a zero divisor |
| `neg()`, `abs()`, `sign()`, `is_zero()`, `is_even()` | |
| `pow(times)`, `shl(count)`, `shr(count)`, `bit_len()` | |
| `gcd(&other)` | never negative |
| `mod_pow(&exponent, &by)`, `inverse(&by)` | from 0 up to the size of `by`; `inverse` is an `Option` |

The time of each shows the numbers, so none is for secrets: `std.crypto` has its own for that.

## Decimals
A `big.Decimal` is an integer and a count of digits behind the point, so `0.1 + 0.2 == 0.3`, as money needs it. `1.50` and `1.5` are equal, and each keeps its digits.

| Function | Gives |
|---|---|
| `Decimal.new(units, scale = 0)` | `new(1999, 2)` is `19.99`; `Decimal.of(&int, scale)` for a `big.Int`, `Decimal.zero()` |
| `Decimal.parse(&text, most = 10_000)` | `Option(big.Decimal)` of `-12.50` or `2.5e-3`. An exponent beyond `most` is `None` |
| `+ - *` | exact: a sum has the digits of the longer one, a product those of both |
| `div(&by, places, rounding = HalfEven)` | `Option`, `None` for a zero divisor. A quotient has no exact digits, so say how many |
| `round(places, rounding = HalfEven)`, `trimmed()` | with exactly `places` digits; without the zeros at the end |
| `str`, `float()`, `units()`, `scale()`, `sign()`, `is_zero()`, `neg()`, `abs()` | |

`big.Rounding` is `HalfEven`, `HalfUp` (away from zero at a tie), `Down` (towards zero), `Up`, `Floor` or `Ceil`.

## Fractions
A `big.Rat` is two integers in lowest terms, the lower one above zero.

| Function | Gives |
|---|---|
| `Rat.new(num, den = 1)`, `Rat.of(&num, &den)` | `Option(big.Rat)`, `None` for a zero `den`; `Rat.zero()` |
| `Rat.parse(&text)` | `Option(big.Rat)` of `-3/4`, `3` or `0.125` |
| `+ - * /`, `neg()`, `sign()` | exact; a zero divisor panics |
| `num()`, `den()`, `str` | the parts; `3/4`, or `3` when whole |
| `decimal(places, rounding)`, `float()` | a `big.Decimal`; an `f64` within one step |
