# Moving, copying and references

Each value has one owner and is freed when the block that holds it ends. To let other code use it you copy it, move it or lend it with a reference. [Why it works this way](../design/ownership.md).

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

## What copies and what moves
- **Copied:** `int`, `u8`, `bool`, `str`, functions, `&` references, and tuples and types made only of these.
- **Moved:** `List`, `any`, `Rc`, types with a `drop`, types that contain themselves, and everything that holds one of these. After `b := a` the value lives in `b`, and using `a` is refused.

Definitions, `=`, arguments, fields and results all move. `a.copy()` makes a second value, and you always have to write it. It copies what a reference points at, also one in an `Option`: `all.get(id).copy()` is an `Option(Note)` for a list of notes.

A field can move out of a name that owns it: after `names := c.names` the other fields of `c` are still there, and `c` is whole again once `c.names` has a new value. That doesn't work out of an item, through a reference, or out of a type with a `drop`, which needs all of its fields: use `copy`, or `replace` to leave something there. A name or a field that is moved inside a loop must get a new value before the round ends.

`self`, the left side of an operator and `?` move like `:=` does, so a value that is only borrowed can't be given away through them.

## References
`&x` lets someone read `x` without taking it. `&mut x` lets them change it, and needs `x` to be a `mut` or a `&mut` itself.

A `&` can be kept in a name, or in the fields and lists that a name holds, and can be returned. **A `&mut` stands alone.** It is a parameter, a name or a result, never a field, an item or a `T`.

### Reading through a reference
There is no operator to dereference: reading a reference reads what it points at. `y := x` copies the value if it is a copied type, also through a `&`, and so do an item, a part of a tuple, an argument and the end of a block. A moved type isn't taken this way, and `y` is a reference.

An `Option` of a reference that a call returns reads the same way: `xs.get(i)` and `ages.get(&name)` give an `Option(int)`, and an `Option(&List(int))` for a list of lists. So does a list of references.

`&x` is always a reference, and so is what a type says: `r: &int = first(&xs)`.

### When you can leave out `&`
**Where a `&` is expected, a value that no name holds can be passed without one, and so can a value of a copied type.** What a call, a constructor, a literal or a match gives, and a part of that, has no name, so the mark would say nothing: `size(made())`, `ages.set(Person("Ann"), 3)`, `line.cut(":")`, `ages.get(name)`.

A name that holds a moved type needs its `&`, since the mark tells lending from giving away, and a `&mut` is always written out. **An argument of a copied type, written without `&`, is read where it stands, whether the function wants a value or a `&`.** So `all.set(note.id, note)` is right, and `f(n, { n = 3, 1 })` gets the old `n`. It is copied only when something changes or moves it before the call starts, so a large array costs nothing otherwise.

### Working with `&mut`
- `=` on a name that holds a `&mut` changes the value it points at. The name points at that value as long as it lives, so it is no `mut`, and `r = &mut other` is refused.
- A `&mut` isn't read into a name. After `y := r`, where `r` holds a `&mut`, `y` is that `&mut`: `y = 1` changes what `r` points at, and `r` can't be used while `y` is. To copy, write the type: `y: int = r`. Where a `&mut` can't stand it is read: where a value is expected, a `T`, a part of a tuple, an item, a closure.
- What a call lends by `&mut` stays lent to the name that gets it: `count := stats.slot(key)`, then `count = 1`.
- A call that returns a `&mut` can stand left of `=`, alone or in front of a field or an item: `grid.at(x, y) = 3`, `find(&mut all, id).count += 1`. It runs once, before the right side. You can call a method that changes on it too: `map.entry(key, []).push(1)`. No other call can be assigned to.
- When a `&mut` is borrowed again, the old one can't be used until the new one is gone.

### Looking inside
`:=` takes a value, also with a pattern on its left: `Pair(a, b) := pair` takes the pair apart. `is` and `for` only look:

- In a value that stays where it is, a field that would move becomes a reference to it. Copied parts are copied.
- A block is a value and not a name, so `{ x } is { Some(it) => it, None => other }` takes `x` apart for good.
- Looking inside `&mut x` gives a `&mut` reference to every part, so `for x in &mut xs { x = x + 1 }` changes the items.

## The three rules
1. **While a `&x` is needed, `x` can't change or move. While a `&mut x` is needed, `x` can't be used at all.** [How long it is needed](borrows.md#how-long-a-borrow-lasts) is below. Different fields, like `s.a` and `s.b`, don't disturb each other.
2. **A reference can't outlive what it points at.** A returned reference may point at anything the function was given a reference to, and all of that stays borrowed, as far as the types allow: an `&int` can't point into a list of strings. A type parameter that stands in no field holds nothing, whatever it is.
3. **Through a `&mut` a function stores a borrow only in a view or in an item of a list, and only one that it was given.** Nothing goes into an `any`. It never stores a borrow of something of its own. Where a `&` outside of a list points, and what a function value holds, never change through a `&mut`, but `[]` and a variant without fields hold nothing, and are assigned through any.

| Instead of | Write |
|---|---|
| `all.push(&x)`, when `all` is a `&mut` and `x` is made here | take `x` as a parameter, or push a copy |
| `h.found = Some(&x)`, when `h` is a `&mut` | give the value back, and set it where `h` has its name |
| `x := self.field`, when `self` is a `&mut` and the field moves | `x := replace(&mut self.field, [])`: leave another value there |
| `shapes.push(View(&x))` with a list of `any` | a type that owns what it holds |

What a call may keep of what it is given, and how long a name stays borrowed, are in [borrows](borrows.md). That is the page for a refusal that says something is still borrowed.

## Several owners with `Rc`
`Rc(value)` can have many owners. The value is freed with the last one.

| Call | Does |
|---|---|
| `s.copy()` | adds an owner, and costs almost nothing |
| `s.value()` | a `&` to the value, which can be read but not changed |
| `s.replace(other)` | gives the value back in exchange for `other`, or `None` when there is another owner |

A name that holds an `Rc` can still be given another one, with `=` or through a `&mut` to it.
