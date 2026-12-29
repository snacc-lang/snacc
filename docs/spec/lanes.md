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
| `Simd.from_or(&xs, at, rest)`, `a.put_some(&var xs, at, mask)` | the same where a list ends: `rest` stands for what it lacks, and only the lanes of the mask are written |
| `Simd.gather(&xs, at)`, `a.scatter(&var xs, at)` | from the items with the numbers in `at`, a value with as many lanes, and back to them |

| To work with it | |
|---|---|
| `a + b`, `a - b`, `a * b`, `a / b`, `-a`, `a.sqrt()`, `a.abs()` | floats |
| `a.trunc()`, `a.floor()`, `a.ceil()`, `a.round()` | to whole numbers, as for one float |
| `a +% b`, `a -% b`, `a *% b` | integers, which wrap around. No lane panics, so there is no plain `+` |
| `a.saturating_add(b)`, `a.saturating_sub(b)` | integers, which stop at the ends of the type |
| `a.both(b)`, `a.either(b)`, `a.differ(b)`, `a.flip()`, `a.shift_left(n)`, `a.shift_right(n)` | the bits of integers. Zeros come in |
| `a.min(b)`, `a.max(b)` | of each two lanes. Where one is a NaN, or both are a zero, it is what `b` has |
| `a.sum()`, `a.product()`, `a.least()`, `a.most()` | one number. `sum` adds the first half of the lanes to the second, and then the halves of that, until one is left |

| To put lanes elsewhere | |
|---|---|
| `a.at([3, 2, 1, 0])` | the lanes with these numbers, as many as there are. A number that no lane has gives 0. As the numbers are `u8`, `table.at(digits.lanes)` looks many up at once |
| `a.reversed()`, `a.rotated(n)` | from the last to the first, and each lane `n` places down |
| `a.zip(b)`, `a.unzip(b)` | one lane of each in turn, as two values, and the way back |
| `a.join(b)`, `a.part(at)` | both in one value, and some lanes of one from `at` on. The type that is asked for says how many: `low: Simd(u8, 8) = a.part(0)` |

| To make other lanes of them | |
|---|---|
| `a.truncate()` | integers. Another integer keeps the low bits. A float loses what is behind the point, and what no lane can have becomes the nearest end, a NaN 0 |
| `a.float()` | the nearest floats |
| `a.bits()` | the same bits as lanes of another type of that size. All NaNs are one, as for `x.bits()` |

```
// How many bytes of each block of 16 are digits.
digits := (block: Simd(u8, 16)) -> int { (block -% Simd.repeat('0')).lt(Simd.repeat(10)).ones() }

// Pixels at half their light, without going around.
dim := (pixels: Simd(u8, 16), by: u8) -> Simd(u8, 16) { pixels.shift_right(1).saturating_sub(Simd.repeat(by)) }
```

`a == b` is one `bool`, as for every type. For an answer in every lane there are `a.eq(b)`, `a.lt(b)` and `a.le(b)`, which give a `Mask(T, n)`:

| A mask | |
|---|---|
| `m.pick(a, b)` | each lane from `a` where it holds, and from `b` where not |
| `m.any()`, `m.all()`, `m.ones()`, `m.first()`, `m.last()` | how many hold, and the first and the last that does, as an `Option(int)` |
| `m.both(other)`, `m.either(other)`, `m.differ(other)`, `m.flip()` | another mask |
| `m.list()`, `Mask.from(all)` | an `Array(bool, n)`, and back |
| `m.bits()` | a `u64` with a bit for each lane, the lowest for the first. For 64 lanes at most |
