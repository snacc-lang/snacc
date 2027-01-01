# From Rust, Go, Python or C

What you would write there, and what you write here: from [Rust](coming/rust.md), [Go](coming/go.md), [Python](coming/python.md) or [C](coming/c.md). The [tour](../tour.md) shows the language in programs.

## Everywhere
```
sign := (n: int) -> str {
    // Leaves the function early, with a value.
    n < 0 => "minus"
    // A value chosen by a condition. An `if` has none.
    size := { n > 9 => "big", "small" }
    // There is no `+` on strings.
    "{size} {n}"
}
main := (sys: System) {
    // Without `mut` it stays 1.
    mut x := 1
    // Goes on until something leaves it.
    while {
        x > 20 => break
        x *= 4
    }
    for i in 0..3 { sys.stdout.print(sign(x + i)) }
}
```
```output
big 64
big 65
big 66
```

If you write a word that another language has, such as `let`, `fn` or `match`, the compiler says what to write here.
