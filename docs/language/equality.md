# Equality of your own

`==` compares the contents of two values, as [values](values.md#equality) says. This page is for a type whose fields do not say what it is.

## Types with their own equality
When the fields of a type don't say what it is, define `==` and `hash`. `hash` returns the value to hash instead of the type itself. Both are called wherever a value is compared or hashed, also inside another value:

```
use std.sort
Bag := (items: List(int)) {
    == := (&self, other: &Self) -> bool { self.items.sorted() == other.items.sorted() }
    hash := (&self) -> List(int) { self.items.sorted() }
}
test "the order means nothing" { Some(Bag([1, 2])) == Some(Bag([2, 1])) }
main := () { }
```
```tests
✓ 1 passed
```

- The two stand together in one block in the file of the type, since equal values must have the same hash.
- Both sides are of one type. So a `Bag(&int)` can't be compared with a `Bag(int)`, while a `List(&int)` can with a `List(int)`.
- A type parameter that isn't `Eq` there can't be compared with `==`.
- That block can't ask more of a type parameter than `Eq` and what the type itself asks, so the functions exist for every value that can be compared.

`hash.of(&a)` from `std.hash` gives an `int` for such a value, the same for two equal ones.

**Don't store a `hash.of` result or compare it with one from another run.** It's no secret, it may differ between versions, and a map with many keys crowded in one part of its table picks a secret seed, after which `hash.of` gives other numbers. Nothing else shows this: a map lists its keys in the order they were added, where [a removed one gives its place to the last](../library/collections/maps.md).
