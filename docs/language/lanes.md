# Lanes

`Simd(T, n)` is `n` numbers of one type that are worked on at once. `n` is a power of two. It is a value like any other: it can be copied, compared, kept in a record and worked out with `@`.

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

**Nothing depends on the machine.** One that works on fewer lanes at once takes them one part after the other. The result is the same to the last bit.

| To make one | |
|---|---|
| `Simd([1, 2, 3, 4])` | from an `Array`, which `a.lanes` gives back |
| `Simd.splat(x)` | the same number in every lane |
| `Simd.load(&xs, at)`, `a.store(&mut xs, at)` | from the items of a list that begin at `at`, and back into one. Panics when they are not all in it |
| `Simd.load_or(&xs, at, rest)`, `a.store_masked(&mut xs, at, mask)` | the same where a list ends: `rest` stands for what it lacks, and only the lanes of the mask are written |
| `text.lanes(at)` | the `n` bytes of a `str` from `at` on, as `Simd(u8, n)`, with no list made of them. Panics when they are not all in it |
| `Simd.gather(&xs, at)`, `a.scatter(&mut xs, at)` | from the items with the numbers in `at`, a value with as many lanes, and back to them |

| To work with it | |
|---|---|
| `a + b`, `a - b`, `a * b`, `a / b`, `-a`, `a.sqrt()`, `a.abs()` | floats |
| `a.trunc()`, `a.floor()`, `a.ceil()`, `a.round()` | to whole numbers, as for one float |
| `a +% b`, `a -% b`, `a *% b` | integers, which wrap around. No lane panics, so there is no plain `+` |
| `a.mul_halves(b)` | 64-bit integers. The lower halves of both, taken as unsigned and multiplied in full |
| `a.saturating_add(b)`, `a.saturating_sub(b)` | integers, which stop at the ends of the type |
| `a.and(b)`, `a.or(b)`, `a.xor(b)`, `a.not()`, `a.shl(n)`, `a.shr(n)` | the bits of integers. Zeros come in |
| `a.min(b)`, `a.max(b)` | of each two lanes. Where one is a NaN, or both are a zero, it is what `b` has |
| `a.sum()`, `a.product()`, `a.reduce_min()`, `a.reduce_max()` | one number. With a NaN among them, the least and the largest depend on where it stands. `sum` adds the first half of the lanes to the second, and then the halves of that, until one is left |

| To put lanes elsewhere | |
|---|---|
| `a.swizzle([3, 2, 1, 0])` | the lanes with these numbers, one for each number. A number that no lane has gives 0. As the numbers are `u8`, `table.swizzle(digits.lanes)` looks many up at once |
| `a.reversed()`, `a.rotated(n)` | from the last to the first, and each lane `n` places down |
| `a.zip(b)`, `a.unzip(b)` | one lane of each in turn, as two values, and the way back |
| `a.join(b)`, `a.extract(at)` | both in one value, and some lanes of one from `at` on. The type that is asked for says how many: `low: Simd(u8, 8) = a.extract(0)` |

| To make other lanes of them | |
|---|---|
| `a.truncate()` | integers. Another integer keeps the low bits. A float loses what is behind the point, and what no lane can have becomes the nearest end, a NaN 0 |
| `a.float()` | the nearest floats |
| `a.bits()` | the same bits as other lanes of the same size in all, and no work. All NaNs are one, as for `x.bits()` |

Where the places of a `swizzle` are known, no byte is read one by one on any CPU. A rotation by whole bytes, written `a.shl(k).or(a.shr(width - k))`, costs one where the CPU has it.

The bytes of lanes are in the order in which they stand in memory: lane 0 first, and in each lane the lowest byte first, on every target. So `Simd([u32(0x04030201)]).bits()` as `Simd(u8, 4)` is `1, 2, 3, 4`.

```
// How many bytes of each block of 16 are digits.
digits := (block: Simd(u8, 16)) -> int { (block -% Simd.splat('0')).lt(Simd.splat(10)).count() }

// Pixels at half their light, without going around.
dim := (pixels: Simd(u8, 16), by: u8) -> Simd(u8, 16) { pixels.shr(1).saturating_sub(Simd.splat(by)) }
```

`a == b` is one `bool`, as for every type. For an answer in every lane there are `a.eq(b)`, `a.lt(b)` and `a.le(b)`, which give a `Mask(T, n)`:

| A mask | |
|---|---|
| `m.select(a, b)` | each lane from `a` where it holds, and from `b` where not |
| `m.any()`, `m.all()`, `m.count()`, `m.first()`, `m.last()` | how many hold, and the first and the last that does, as an `Option(int)` |
| `m.and(other)`, `m.or(other)`, `m.xor(other)`, `m.not()` | another mask |
| `m.list()`, `Mask.from(all)` | an `Array(bool, n)`, and back |
| `m.bits()` | a `u64` with a bit for each lane, the lowest for the first. For 64 lanes at most |

## For each level
A program is made for the lowest [level](machine.md#instructions-are-library-data) of its CPU family, unless `--level` says more. What that level has no instruction for takes several. `@PerLevel` compiles a function for each level, and a call goes to the best one that the CPU has:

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

- The result is the same at every level, so nobody sees which one ran, but for the time.
- Put it in front of the function with the loop, not of what the loop calls. A call that goes through the choice is a call.
- What is written out in the function is made for its level, and so are the functions written inside of it. A call that stays goes to the ordinary function, or to the copy for the same level when that is `@PerLevel` too.
- The first such call asks the CPU, and no other does.
- `swizzle`, `floor` and `round` are `@PerLevel` themselves: in an ordinary function they are a call, and in one with the attribute an instruction or a few.
- A family with one level, like ARM, and a program for the highest one compile the function once.
- The copies are called `main.marked for v3` and so on in `snacc debug` and in the symbols of `--debug`. A trace has only `marked`.
- It pays where a loop has work on lanes that the lowest level lacks: tables with `swizzle`, or 32 bytes at once. Measure it, since each copy takes room.
