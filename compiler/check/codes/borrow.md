# Borrowing and dropping

## `drop.pattern.apart`
A value with `drop!` would be taken apart.

```
File := (n: List(int)) { drop! := (&mut self) { self.n = [] } }
f := () -> int { File(n) := File([1]), n.len() }
```

## `drop.function.called`
`drop!` is called.

```
File := (n: int) { drop! := (&mut self) { self.n = 0 } }
f := () { mut a := File(1), a.drop!() }
```

## `drop.function.shape`
`drop!` is not a function of the whole type, or takes or gives something.

```
List(T) {
    drop! := (&mut self) { _ = self.pop!() }
}
```

## `borrow.value.busy`
The name is borrowed.

```
f := () -> int {
    mut all := [1, 2]
    first := &all[0]
    all.push!(3)
    first.copy()
}
```

## `borrow.value.outlives`
The reference would outlive what it points at, or a `drop!` could still look through it.

```
f := () -> &int {
    a := 1
    &a
}
```

## `borrow.reference.behind`
A `&` would be pointed anew through a `&mut`, or a reference would go into an `any`.

```
f := (at: &mut Option(&List(int)), y: &List(int)) { at = Some(y) }
```

## `borrow.reference.inside`
A `&mut` would be a part, an item or a `T`.

```
g := (h: &(int, &mut List(int))) -> int { 0 }
```
