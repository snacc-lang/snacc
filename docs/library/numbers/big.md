# std.big

Integers, exact decimals and fractions of any size. They are plain values: `+ - *`, `<` and `==` work on them and borrow both sides.

```parts
use std.big

factorial := (n: int) -> big.Int {
    mut out := big.Int.from(1)
    for i in 2..n + 1 { out = out * big.Int.from(i) }
    out
}
```

## Integers
`big.Int.from(n)` and `big.Int.parse(&text)` make one. `/` and `%` round toward zero as for `int`, and dividing by zero panics. `pow`, `gcd`, `mod_pow` and `inverse` are there too.

**Don't use these for secrets**: the running time depends on the values. [`std.crypto`](../crypto/README.md) has its own arithmetic.

## Decimals
A `big.Decimal` is an integer plus a number of digits after the point, so `0.1 + 0.2 == 0.3`, which is what you want for money. `1.50` and `1.5` are equal, and each keeps its digits.

`big.Decimal.new(1999, 2)` is `19.99`, and `Decimal.parse` reads one from text. `+ - *` are exact. A quotient may not be, so `div` and `round` take the number of places and how to round.

`big.Rounding` is `HalfEven`, `HalfUp` (away from zero at a tie), `Down` (towards zero), `Up`, `Floor` or `Ceil`.

## Fractions
A `big.Rat` is a fraction in lowest terms with a positive denominator.

`big.Rat.new(num, den)` and `Rat.parse("-3/4")` make one, and `+ - * /` are exact. `snacc doc big` lists all three types, with what each does.

## Example

```test
use std.big
use std.strings

test "integers" {
    of := (text: str) -> big.Int { big.Int.parse(&text).expect("a number") }
    a := big.Int.from(2).pow(100)
    "{a}" == "1267650600228229401496703205376" and a == of("1267650600228229401496703205376")
    a.print(16) == "1{"0".repeat(25)}" and a.bit_len() == 101 and a.int() == None
    b := big.Int.from(1000)
    a.div_rem(&b) == Some((a / b, a % b)) and "{a % b}" == "376"
    (a - a).is_zero() and big.Int.zero().sign() == 0 and a.neg().abs() == a and a.is_even()
    a.shl(1) == a + a and a.shr(100).int() == Some(1) and a.float() > 1.0e30
    big.Int.from(12).gcd(&big.Int.from(18)).int() == Some(6)
    big.Int.from(3).mod_pow(&big.Int.from(5), &big.Int.from(7)).int() == Some(5)
    big.Int.from(3).inverse(&big.Int.from(7)).map((n) { "{n}" }) == Some("5")
    big.Int.from_bytes(&[1, 0]).int() == Some(256) and big.Int.from(256).bytes() == [1, 0]
}
test "fractions" {
    third := big.Rat.parse("1/3").expect("not by zero")
    half := big.Rat.parse("0.5").expect("a fraction")
    "{third + half}" == "5/6" and "{half - third}" == "1/6" and "{half * third}" == "1/6"
    "{half / third}" == "3/2" and third < half and third.neg().sign() == -1
    "{(half / third).num()}" == "3" and "{half.den()}" == "2" and half.float() == 0.5
    third.decimal(3) == big.Decimal.new(333, 3) and big.Rat.zero().sign() == 0
    big.Rat.from(&big.Int.from(4), &big.Int.from(8)) == Some(half)
}
test "decimals" {
    price := big.Decimal.parse("19.99").expect("a decimal")
    total := price * big.Decimal.new(3)
    "{total}" == "59.97" and total == big.Decimal.new(5997, 2) and total.scale() == 2
    "{total.round(1)}" == "60.0" and total.round(0, big.Rounding.Down).units().int() == Some(59)
    share := total.div(&big.Decimal.new(7), 4).expect("not by zero")
    "{share}" == "8.5671" and share.float() > 8.5 and share.sign() == 1 and not share.is_zero()
    (share - share).is_zero() and "{share.neg().abs()}" == "8.5671"
    "{big.Decimal.from(&big.Int.from(150), 2).trimmed()}" == "1.5" and big.Decimal.zero() < price
}
```
