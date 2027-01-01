# Lists, arrays and lanes

## `type.index.unsupported`
A value has no items.

```
f := (n: int) -> int { n[0] }
```

## `type.index.bounds`
An index that is known lies outside of an `Array`.

```
main := () { a: Array(u8, 2) = [1, 2], _ = a[2] }
```

## `type.loop.changed`
A loop goes over an iterator behind a `&`. Each round changes it, so the line has to say `&mut`.

```
Down := (n: int) { next! := (&mut self) -> Option(int) { self.n -= 1, None } }
f := (d: &mut Down) { for n in &d { _ = n } }
```

## `type.loop.unsupported`
A loop goes over something that has no items.

```
f := () { for x in 3 { _ = x } }
```

## `type.range.place`
A range is used as an index. A part of a list is `x.slice(from, to)`.

```
f := (xs: &List(int)) -> List(int) { xs[1..3] }
```

## `type.array.count`
An `Array` gets another number of items than it has.

```
main := () { a: Array(u8, 3) = [1, 2, 3, 4], _ = a }
```

## `type.array.length`
An `Array` has a negative length.

```
f := (x: &Array(int, -1)) -> int { x.len() }
```

## `type.array.size`
An `Array` is too large for the stack.

```
main := () { a: Array(int, 1_000_000) = Array.repeat(1), _ = a[2] }
```

## `type.lane.count`
The number of lanes is no power of two.

```
f := (a: &Simd(f32, 3)) -> f32 { a.sum() }
```

## `type.lane.width`
Lanes are turned by their bits into others that are smaller or larger together, products have another type than asked for, or two values are joined to fewer or more lanes than both have.

```
f := (a: Simd(f32, 2)) -> Simd(u64, 2) { a.bits() }
main := () { _ = f(Simd([1, 2])) }
```

## `type.lane.wrapping`
Lanes of integers have only operators that wrap.

```
f := (a: Simd(int, 2)) -> Simd(int, 2) { a + a }
main := () { _ = f(Simd([1, 2])) }
```
