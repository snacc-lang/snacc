# Lanes

`Simd(T, n)` is `n` numbers of one type that are processed at once (SIMD), for tight loops over numbers or bytes. `n` is a power of two. It is a value like any other: you can copy it, compare it, keep it in a record and evaluate it with `@`.

```
dot := (a: &List(f32), b: &List(f32)) -> f32 {
    mut sum: Simd(f32, 8) = Simd.splat(0)
    mut i := 0
    while i + 8 <= a.len() { sum = sum + Simd.load(a, i) * Simd.load(b, i), i = i + 8 }
    mut out := sum.sum()
    while i < a.len() { out = out + a[i] * b[i], i = i + 1 }
    out
}
```

**The result doesn't depend on the machine.** A CPU that handles fewer lanes at once does them one part after the other, and the result is the same to the last bit.

## Making and storing
| Written | Does |
|---|---|
| `Simd([1, 2, 3, 4])` | from an `Array`, which `a.lanes` gives back |
| `Simd.splat(x)` | the same number in every lane |
| `Simd.load(&xs, at)`, `a.store(&mut xs, at)` | from the items of a list that begin at `at`, and back into one. Panics when they are not all in it |
| `Simd.load_or(&xs, at, rest)`, `a.store_masked(&mut xs, at, mask)` | the same where a list ends: `rest` stands for what it lacks, and only the lanes of the mask are written |
| `text.lanes(at)` | the `n` bytes of a `str` from `at` on, as `Simd(u8, n)`, without making a list. Panics when they are not all in it |
| `Simd.gather(&xs, at)`, `a.scatter(&mut xs, at)` | from the items with the indices in `at`, a value with as many lanes, and back to them |

## Calculating
| Written | Does |
|---|---|
| `a + b`, `a - b`, `a * b`, `a / b`, `-a`, `a.sqrt()`, `a.abs()` | floats |
| `a.trunc()`, `a.floor()`, `a.ceil()`, `a.round()` | to whole numbers, as for one float |
| `a +% b`, `a -% b`, `a *% b` | integers, which wrap around. No lane panics, so there is no plain `+` |
| `a.mul_halves(b)` | 64-bit integers. The lower halves of both, taken as unsigned and multiplied in full |
| `a.mul_high(b)` | integers. The upper half of each product |
| `a.mul_wide(b)` | integers. The whole products, in lanes of twice the size: `Simd(i16, 8)` gives `Simd(i32, 8)` |
| `a.mul_pairs(b)` | the same, with each two neighbours added: lane 0 is `a0 * b0 + a1 * b1`. That sum wraps around |
| `a.saturating_add(b)`, `a.saturating_sub(b)` | integers, which stop at the ends of the type |
| `a.and(b)`, `a.or(b)`, `a.xor(b)`, `a.not()`, `a.shl(n)`, `a.shr(n)`, `a.sar(n)` | the bits of integers. Zeros come in, and for `sar` the top bit, as with [`bits`](../library/core.md#bits). `n` below 0, or the width of a lane or more, panics |
| `a.min(b)`, `a.max(b)` | of each two lanes. Where one is a NaN, or both are a zero, the result is what `b` has |
| `a.sum()`, `a.product()`, `a.reduce_min()`, `a.reduce_max()` | one number. With a NaN among them, the minimum and maximum depend on where it is. `sum` adds the first half of the lanes to the second, then the halves of that, until one is left |
| `a.total()` | the sum of integers as an `int`, which doesn't wrap around |

`a == b` is one `bool`, as for every type. For an answer per lane use [masks](#masks).

```
// How many bytes of each block of 16 are digits.
digits := (block: Simd(u8, 16)) -> int { (block -% Simd.splat('0')).lt(Simd.splat(10)).count() }

// Pixels at half their light, without going around.
dim := (pixels: Simd(u8, 16), by: u8) -> Simd(u8, 16) { pixels.shr(1).saturating_sub(Simd.splat(by)) }
```

## Masks
`a.eq(b)`, `a.lt(b)` and `a.le(b)` give a `Mask(T, n)`:

| Written | Does |
|---|---|
| `m.select(a, b)` | each lane from `a` where it holds, and from `b` where not |
| `m.any()`, `m.all()`, `m.count()`, `m.first()`, `m.last()` | how many lanes hold, and the first and the last that does, as an `Option(int)` |
| `m.and(other)`, `m.or(other)`, `m.xor(other)`, `m.not()` | another mask |
| `m.array()`, `Mask.from(all)` | an `Array(bool, n)`, and back |
| `m.cast()` | the same lanes for numbers of another type, as the expected type says |
| `m.bits()` | a `u64` with a bit for each lane, the lowest for the first. Panics with more than 64 lanes |

What lanes of one type say can choose lanes of another:

```test
nearer := (far: Simd(f32, 4), best: Simd(f32, 4), old: Simd(i32, 4), index: i32) -> Simd(i32, 4) {
    far.lt(best).cast().select(Simd.splat(index), old)
}

test "the lanes that are nearer have the new index" {
    nearer(Simd([1.0, 5.0, 2.0, 9.0]), Simd.splat(3.0), Simd.splat(-1), 7).lanes == [7, -1, 7, -1]
}
```

## Rearranging lanes
| Written | Does |
|---|---|
| `a.swizzle([3, 2, 1, 0])` | the lanes with these numbers, one for each number. A number that no lane has gives 0. The numbers are `u8`, so `table.swizzle(digits.lanes)` looks up many at once |
| `a.reversed()`, `a.rotated(n)` | from the last to the first, and each lane `n` places down |
| `a.zip(b)`, `a.unzip(b)` | one lane of each in turn, as two values, and the way back |
| `a.join(b)`, `a.extract(at)` | both in one value, and some lanes of one from `at` on. The expected type says how many: `low: Simd(u8, 8) = a.extract(0)` |

Where the indices of a `swizzle` are known at compile time, no CPU reads a byte one by one in a function with [`@PerLevel`](#for-each-level). `a.join(b)` and then such a `swizzle` takes bytes across two values. A rotation by whole bytes, written `a.shl(k).or(a.shr(width - k))`, costs a single byte rotation where the CPU has one.

## Converting
| Written | Does |
|---|---|
| `a.truncate()` | to integers. Another integer keeps the low bits. A float loses its fraction, and what no lane can hold becomes the nearest end, a NaN 0 |
| `a.saturate()` | to other integers, as the nearest number that they have: 300 is 255 as a `u8`, and -1 is 0 |
| `a.float()` | the nearest floats |
| `a.bits()` | the same bits as other lanes of the same total size, at no cost. All NaNs are one, as for `x.bits()` |

The bytes of lanes are in memory order: lane 0 first, and in each lane the lowest byte first, on every target. So `Simd([u32(0x04030201)]).bits()` as `Simd(u8, 4)` is `1, 2, 3, 4`.

## For each level
A program is built for the lowest [level](machine.md#targets-and-cpu-levels) of its CPU family, unless `--level` says more. What that level has no instruction for takes several. `@PerLevel` compiles a function once for each level, and a call goes to the best one that the CPU has:

```
// How many bytes have a bit in both tables, by their two halves.
@PerLevel
marked := (all: &List(u8), low: Simd(u8, 16), high: Simd(u8, 16)) -> int {
    mut out := 0
    for i in 0..all.len() / 16 {
        block: Simd(u8, 16) = Simd.load(all, i * 16)
        hits := low.swizzle(block.and(Simd.splat(15)).lanes).and(high.swizzle(block.shr(4).lanes))
        out += hits.eq(Simd.splat(0)).not().count()
    }
    out
}
```

It pays off where a loop does work on lanes that the lowest level lacks, like tables with `swizzle`, or 32 bytes at once. Measure it, since each copy takes space.

- The result is the same at every level, so only the time shows which one ran.
- Put it on the function with the loop, not on what the loop calls, since a call that goes through the choice stays a call.
- **The level does not go along with calls.** It covers what is inlined into the function, and the functions written inside it. A call that stays goes to the ordinary function, which is compiled for the level of the program, or to the copy for the same level when that one is `@PerLevel` too. So put `@Inline(Always)` on the small functions of a loop. `snacc debug why` says which calls stayed and why.
- Only the first such call asks the CPU.
- `swizzle`, `floor` and `round` are `@PerLevel` themselves. In an ordinary function they are a call, in one with the attribute a few instructions or one.
- A family with one level, like ARM, and a program built for the highest level compile the function once.
- The copies are called `main.marked for v3` and so on in `snacc debug` and in the symbols of `--debug`. A trace says only `marked`.
