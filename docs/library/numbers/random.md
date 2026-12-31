# std.random

`Source` has `bytes(count) -> List(u8)`, good enough for keys, and `seed() -> u64`. A `Rng` gives the same numbers for the same seed, for games and tests: `mut dice := random.Rng.new(sys.random.seed())`, then:

| Function | Gives |
|---|---|
| `next!()`, `bytes!(count)` | a `u64` of any bits, and so many bytes |
| `below!(limit)`, `range!(from, to)` | an `int` up to, not including, the last |
| `float!()`, `chance!(part)` | an `f64` from 0.0 up to 1.0, and `True` in that part of all cases |
| `choose!(&list)` | `Option(T)`, a copy of one item |
| `sample!(&list, count)` | `List(T)`, copies of so many different items |
| `shuffle!(&mut list)` | nothing |

## Example

```test
use std.random
use std.testing

test "the same seed gives the same numbers" {
    mut rng := random.Rng.new(7)
    mut other := random.Rng.new(7)
    rng.next!() == other.next!()
    rng.bytes!(4) == other.bytes!(4)
}
test "numbers and choices" {
    mut rng := random.Rng.new(7)
    dice := rng.range!(1, 7)
    dice >= 1 and dice < 7
    rng.below!(10) < 10
    part := rng.float!()
    part >= 0.0 and part < 1.0
    rng.chance!(1.0) and not rng.chance!(0.0)
    mut cards := [1, 2, 3]
    rng.shuffle!(&mut cards)
    cards.len() == 3
    rng.choose!(&cards) is Some(card) and cards.has(&card)
    rng.sample!(&cards, 2).len() == 2
}
test "entropy" {
    // `&sys.random` in a program.
    from := testing.entropy(1)
    mut rng := random.Rng.new(from.seed())
    from.bytes(16).len() == 16
    rng.below!(2) < 2
}
```
