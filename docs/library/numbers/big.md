# std.big

Integers, exact decimals and fractions of any size. They are plain values: `+ - *`, `<` and `==` work on them and borrow both sides.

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
| `Int.parse(&text, base = 10)` | `Option(big.Int)`, in base 2 to 36, with a `-` in front of one below 0 |
| `Int.from_bytes(&bytes)`, `bytes()` | from and to the magnitude as big-endian bytes |
| `str`, `print(base)`, `int()`, `float()` | text; `Option(int)`; the nearest `f64`, infinite when too large |
| `+ - *`, `/ %` | as for `int`: the quotient rounds toward zero. Dividing by zero panics |
| `div_rem(&by)` | `Option((big.Int, big.Int))`, `None` for a zero divisor |
| `neg()`, `abs()`, `sign()`, `is_zero()`, `is_even()` | |
| `pow(times)`, `shl(count)`, `shr(count)`, `bit_len()` | a negative `times` or `count` panics |
| `gcd(&other)` | never negative |
| `mod_pow(&exponent, &by)`, `inverse(&by)` | from 0 up to the magnitude of `by`; `inverse` is an `Option` |

**Don't use these for secrets**: the running time depends on the values. [`std.crypto`](../crypto/README.md) has its own arithmetic.

## Decimals
A `big.Decimal` is an integer plus a number of digits after the point, so `0.1 + 0.2 == 0.3`, which is what you want for money. `1.50` and `1.5` are equal, and each keeps its digits.

| Function | Gives |
|---|---|
| `Decimal.new(units, scale = 0)` | `new(1999, 2)` is `19.99`; `Decimal.from(&int, scale)` for a `big.Int`, `Decimal.zero()` |
| `Decimal.parse(&text, most = 10_000)` | `Option(big.Decimal)` of `-12.50`, `2.5e-3` or `1e+5`. An exponent beyond `most` is `None` |
| `new(unscaled, places)` and the others that take places | negative places panic |
| `+ - *` | exact: a sum has as many places as the longer operand, a product as many as both together |
| `div(&by, places, rounding = HalfEven)` | `Option`, `None` for a zero divisor. A quotient may not be exact, so you choose the places |
| `round(places, rounding = HalfEven)`, `trimmed()` | with exactly `places` digits; without trailing zeros |
| `str`, `float()`, `units()`, `scale()`, `sign()`, `is_zero()`, `neg()`, `abs()` | |

`big.Rounding` is `HalfEven`, `HalfUp` (away from zero at a tie), `Down` (towards zero), `Up`, `Floor` or `Ceil`.

## Fractions
A `big.Rat` is a fraction in lowest terms with a positive denominator.

| Function | Gives |
|---|---|
| `Rat.new(num, den = 1)`, `Rat.from(&num, &den)` | `Option(big.Rat)`, `None` for a zero `den`; `Rat.zero()` |
| `Rat.parse(&text)` | `Option(big.Rat)` of `-3/4`, `3` or `0.125` |
| `+ - * /`, `neg()`, `sign()` | exact; a zero divisor panics |
| `num()`, `den()`, `str` | the parts; `3/4`, or `3` when whole |
| `decimal(places, rounding)`, `float()` | a `big.Decimal`; an `f64` within one step |

## Example

```test
use std.big
use std.strings

test "integers" {
    of := (text: str) -> big.Int { big.Int.parse(&text).expect("a number") }
    a := big.Int.new(2).pow(100)
    "{a}" == "1267650600228229401496703205376" and a == of("1267650600228229401496703205376")
    a.print(16) == "1{"0".repeat(25)}" and a.bit_len() == 101 and a.int() == None
    b := big.Int.from_u64(1000)
    a.div_rem(&b) == Some((a / b, a % b)) and "{a % b}" == "376"
    (a - a).is_zero() and big.Int.zero().sign() == 0 and a.neg().abs() == a and a.is_even()
    a.shl(1) == a + a and a.shr(100).int() == Some(1) and a.float() > 1.0e30
    big.Int.new(12).gcd(&big.Int.new(18)).int() == Some(6)
    big.Int.new(3).mod_pow(&big.Int.new(5), &big.Int.new(7)).int() == Some(5)
    big.Int.new(3).inverse(&big.Int.new(7)).map((n) { "{n}" }) == Some("5")
    big.Int.from_bytes(&[1, 0]).int() == Some(256) and big.Int.new(256).bytes() == [1, 0]
}
test "fractions" {
    third := big.Rat.new(1, 3).expect("not by zero")
    half := big.Rat.parse("0.5").expect("a fraction")
    "{third + half}" == "5/6" and "{half - third}" == "1/6" and "{half * third}" == "1/6"
    "{half / third}" == "3/2" and third < half and third.neg().sign() == -1
    "{(half / third).num()}" == "3" and "{half.den()}" == "2" and half.float() == 0.5
    third.decimal(3) == big.Decimal.new(333, 3) and big.Rat.zero().sign() == 0
    big.Rat.from(&big.Int.new(4), &big.Int.new(8)) == Some(half)
}
test "decimals" {
    price := big.Decimal.parse("19.99").expect("a decimal")
    total := price * big.Decimal.new(3)
    "{total}" == "59.97" and total == big.Decimal.new(5997, 2) and total.scale() == 2
    "{total.round(1)}" == "60.0" and total.round(0, big.Rounding.Down).units().int() == Some(59)
    share := total.div(&big.Decimal.new(7), 4).expect("not by zero")
    "{share}" == "8.5671" and share.float() > 8.5 and share.sign() == 1 and not share.is_zero()
    (share - share).is_zero() and "{share.neg().abs()}" == "8.5671"
    "{big.Decimal.from(&big.Int.new(150), 2).trimmed()}" == "1.5" and big.Decimal.zero() < price
}
```
