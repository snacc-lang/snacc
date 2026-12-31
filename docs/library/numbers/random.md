# std.random

Random numbers from the system, and repeatable ones from a seed.

`sys.random` is a `Source`. It has `bytes(count) -> List(u8)`, good enough for keys, and `seed() -> u64`. A negative `count` panics, and so does an empty range in the table below.

`random.below(&sys.random, limit)` is an `int` in `[0, limit)`, each as likely as any other, and fit for secrets. Take it to pick the characters of a password or a token: a `Rng` has only the 64 bits of its seed, and `next % limit` favors small numbers.

A `Rng` gives the same numbers for the same seed, for games and tests. It is not for keys. Make one with `mut dice := random.Rng.new(sys.random.seed())`:

| Function | Gives |
|---|---|
| `next!()`, `bytes!(count)` | a random `u64`; `count` bytes |
| `below!(limit)`, `range!(from, to)` | an `int` below `limit`, from 0; an `int` from `from` up to, not including, `to` |
| `float!()`, `chance!(part)` | an `f64` in `[0.0, 1.0)`; `True` with probability `part` |
| `choose!(&list)` | `Option(T)`, a copy of one item |
| `sample!(&list, count)` | `List(T)`, copies of `count` different items, or all of them if there are fewer |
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
test "a password" {
    // `&sys.random` in a program.
    source := testing.entropy(1)
    from := "abcdefghjkmnpqrstuvwxyz23456789"
    mut word: List(u8) = []
    for _ in 0..16 { word.push!(from[random.below(&source, from.len())]) }
    str.from(&word).len() == 16
}
test "entropy" {
    // `&sys.random` in a program.
    from := testing.entropy(1)
    mut rng := random.Rng.new(from.seed())
    from.bytes(16).len() == 16
    rng.below!(2) < 2
}
```
