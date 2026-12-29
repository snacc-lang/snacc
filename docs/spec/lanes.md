# Lanes

`Simd(T, n)` is `n` numbers of one type that are worked on at once. `n` is a power of two. It is a value like any other: it can be copied, compared, kept in a record and worked out with `@`.

```
dot := (a: &List(f32), b: &List(f32)) -> f32 {
    var sum: Simd(f32, 8) = Simd.repeat(0)
    var i := 0
    while i + 8 <= a.len() { sum = sum + Simd.from(a, i) * Simd.from(b, i), i = i + 8 }
    var out := sum.sum()
    while i < a.len() { out = out + a[i] * b[i], i = i + 1 }
    out
}
```

**Nothing depends on the machine.** One that works on fewer lanes at once takes them one part after the other. The result is the same to the last bit.

| To make one | |
|---|---|
| `Simd([1, 2, 3, 4])` | from an `Array`, which `a.lanes` gives back |
| `Simd.repeat(x)` | the same number in every lane |
| `Simd.from(&xs, at)`, `a.put(&var xs, at)` | from the items of a list that begin at `at`, and back into one. Panics when they are not all in it |

| To work with it | |
|---|---|
| `a + b`, `a - b`, `a * b`, `a / b`, `a.sqrt()` | floats |
| `a +% b`, `a -% b`, `a *% b` | integers, which wrap around. No lane panics, so there is no plain `+` |
| `a.both(b)`, `a.either(b)`, `a.differ(b)`, `a.shift_left(n)`, `a.shift_right(n)` | the bits of integers. Zeros come in |
| `a.min(b)`, `a.max(b)` | of each two lanes. Where one is a NaN, or both are a zero, it is what `b` has |
| `a.sum()`, `a.least()`, `a.most()` | one number. `sum` adds the first half of the lanes to the second, and then the halves of that, until one is left |

`a == b` is one `bool`, as for every type. For an answer in every lane there are `a.eq(b)`, `a.lt(b)` and `a.le(b)`, which give a `Mask(T, n)`:

| A mask | |
|---|---|
| `m.pick(a, b)` | each lane from `a` where it holds, and from `b` where not |
| `m.any()`, `m.all()`, `m.ones()`, `m.first()` | `first` is an `Option(int)` |
| `m.both(other)`, `m.either(other)`, `m.list()` | `list` gives an `Array(bool, n)` |
