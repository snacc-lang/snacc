# Moving, copying and references

## Small values copy, large ones move
- **Copied freely:** `int`, `u8`, `bool`, `str`, functions, `&` references, and tuples and types made only of these.
- **Moved:** `List`, `any`, types that contain themselves, and everything holding one of these. After `b := a` the value lives in `b`, and using `a` is refused.

Definitions, `=`, arguments, fields and results all move. `a.copy()` makes a second value and is always written out. A value is freed when the block holding it ends.

A value moves out of a whole name only, never out of a field or an item: use `copy`, or a reference. A name moved inside a loop must get a new value before the round ends.

## References
`&x` lets someone read `x` without taking it. `&mut x` lets them change it.

```
sum := (xs: &List(int)) -> int {
    mut total := 0
    for x in xs { total = total + x }
    total
}

clear := (xs: &mut List(int)) { xs = [] }

demo := () -> int {
    mut xs := [1, 2, 3]
    before := sum(&xs)
    clear(&mut xs)
    before + sum(&xs)
}
```

A function of a type that takes `&mut self` ends in `!`.

- **Reading a reference reads what it points at.** There is no symbol for following one. `y := x` takes the value when that is copied freely, also from a `&`, and so do an item, a part of a tuple, an argument and the end of a block. What moves is not taken: there `y` is a reference too.
- **A name can hold a `&mut`, so a `&mut` is not read into one.** After `y := r`, where `r` holds a `&mut`, `y` is that `&mut`: `y = 1` changes what `r` points at, and `r` rests while `y` is used. A copy says its type, `y: int = r`. Wherever a `&mut` cannot stand it is read: where a value is asked for, a `T`, a part of a tuple, an item, a closure.
- What a call lends by `&mut` stays lent to the name it gets: `count := stats.slot!(key)`, then `count = 1`.
- **What is copied freely is lent without a mark.** Where a `&` is wanted, `x` stands for `&x`: `line.cut(":")`, `ages.get(name)`, `draw({ on => "yes", name })`. A copy and the value itself look the same to someone who only reads. What moves needs its `&`, so that a reader sees whether a list is lent or given away, and a `&mut` is always written out.
- `&x` is always a reference, and so is what a type says: `r: &int = first(&xs)`.
- An `Option` of a reference that a call gives is read like the reference: `xs.get(i)` and `ages.get(&name)` give an `Option(int)`, and an `Option(&List(int))` for a list of lists. A list of references gives the same: there is no reference to a reference to hold on to.
- `=` on a name holding a `&mut` changes the value it points at. The name points at that value for as long as it lives, so it is no `mut`, and `r = &mut other` is refused.
- A call that gives a `&mut` can stand on the left of `=`, alone or in front of a field or an item: `grid.at!(x, y) = 3`, `find(&mut all, id).count += 1`. It runs once, before the right side. A `!` method can be called on it too, `map.entry!(key, []).push!(1)`. A call that gives anything else is no place.
- `&mut x` needs `x` to be a `mut`, or a `&mut` itself.
- A `&mut` used again is borrowed on: until the new one is gone, the old one rests.
- A `&` can be kept in a name, or in the fields and lists that a name holds, and returned.
- **A `&mut` stands alone.** It is a parameter, a name or a result, never a field, an item or a `T`. So no copy is ever a second way to change something.

## Looking inside
`:=` takes a value, also with a pattern on its left: `Pair(a, b) := pair` takes the pair apart. `is` and `for` only look. When they look inside something that stays where it is, a field that would move becomes a reference to that field. Copied parts are copied. A block is a value and not a name, so `{ x } is { Some(it) => it, None => other }` takes `x` apart for good. Looking inside `&mut x` gives a `&mut` reference to every part, so `for x in &mut xs { x = x + 1 }` changes the items.

## The three rules
1. **While a `&x` is needed, `x` cannot change or move. While a `&mut x` is needed, `x` cannot be used at all.** When it is needed, is [below](#how-long-a-borrow-lasts). Different fields, like `s.a` and `s.b`, do not disturb each other.
2. **A reference cannot outlive what it points at.** A returned reference may point at anything the function was given a reference to, and all of that stays borrowed as far as the types allow. So an `&int` cannot point into a list of strings.
3. **A reference is never put behind a `&mut`, and never into an `any`.** Only names, and values while they are made, hold references. So no function can hide one in what it is given to change, and reading a call is enough to know what stays borrowed.

| Instead of | write |
|---|---|
| `all.push!(&x)`, when `all` is a `&mut` | give the list back, `all.pushed(&x)`, and push where the list has its name |
| `parser.use!(&text)` that keeps the string | `Parser(&text)`: hand it over when the value is made |
| `x := self.field`, when `self` is a `&mut` and the field moves | `x := replace(&mut self.field, [])`: leave another value there |
| `shapes.push!(View(&x))` with a list of `any` | a type that owns what it holds |

`xs.push!(&x)` is fine when `xs`, or what holds it, is a name of this function. It is `xs = xs.pushed(&x)`.

A function counts as holding references, since it finds the names around it where they stand. So it cannot outlive them. **A `T` holds none.** When a generic function is used with a `T` that holds references, it is checked again, and a refusal names both the use and the line in the function that does not fit.

What a round of a loop borrows to a name outside is still borrowed in the next round. An iterator without a name lives until its loop is done.

## How long a borrow lasts
**A change ends the borrows in its way, and a name that held one cannot be used after it.** A new value makes the name usable again. In a loop the next round counts as after. A type with a `drop!` that can look at the borrow needs it until its block ends.

```refused
main.sn:3:8: cannot borrow `xs` while it is borrowed [borrow.value.busy]
  3 |     xs.push!(3) // here
    |        ^^^^^
  borrowed here
    2 |     r := &xs[0]
      |          ^^^^^^
      |     ^ `r` may hold the borrow
  `r` is used later
    4 |     r.copy()
      |       ^^^^
```

**A call `x.method()` in the file of the type borrows only the fields that the method touches**, itself or through other methods of the file. A method that does more with `self` than `self.field` and `self.method()` borrows all of `x`, and so does every call from another file.

```refused
main.sn:3:59: cannot borrow `self` while it is borrowed [borrow.value.busy]
  3 |     show! := (&mut self) { for line in &self.lines { self.clear!(), print(line) } } // here
    |                                                           ^^^^^^
    |                                        ^^^^^^^^^^^ borrowed here
  `clear!` touches `lines` here
    2 |     clear! := (&mut self) { self.lines = [] }
      |                                  ^^^^^
```

What an expression holds has no name, so it stays borrowed until the expression is done, and what a `for` goes through until the loop is.

Rule 1 holds inside one expression too. Things happen from left to right, and what was already looked at stays as it is until the whole expression is done:

| While this is worked out | this cannot change or move |
|---|---|
| the right side of an operator | the left side, unless it is a number |
| `i` in `xs[i]` | `xs` |
| a later argument, item or field | what the earlier ones borrow |
| the test of a match | the value that is looked at, and what the match took from it |

An argument that is only a name, `x`, `&x` or `&mut x`, says which place is meant, and that place is looked at when the call starts. So the later arguments can use the name as usual, as long as it does not move: `add(&mut x, x.next!())` does the same as `x.add!(x.next!())`. Everything else stays borrowed as the table says, since `&xs[0]` or a reference that a function gave could point at something that goes away.

**Code that may not run is not relied on.** After `a and b`, a name that `b` moves is gone, and a name that was gone before stays gone, even if `b` gives it a new value. What the test of a match moves is gone for the matches below it.

**Taking is taking, whoever does it.** `self`, the left side of an operator and `?` follow the same rule as `:=`: what is only borrowed cannot be given away.

## Several owners
`Rc(value)` can have many owners: `s.copy()` adds one and costs almost nothing. `s.value()` gives a `&` to what it holds. That can be read, not changed, and is freed with the last owner. `s.swap!(other)` gives the value back in exchange for `other`, or `None` when there is another owner. A name that holds one can still be given another, with `=` or through a `&mut` to it.
