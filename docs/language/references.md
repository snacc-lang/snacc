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

You can only move a whole name, never a field or an item out of one: use `copy` or a reference. A name that is moved inside a loop must get a new value before the round ends.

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
1. **While a `&x` is needed, `x` can't change or move. While a `&mut x` is needed, `x` can't be used at all.** [How long it is needed](#how-long-a-borrow-lasts) is below. Different fields, like `s.a` and `s.b`, don't disturb each other.
2. **A reference can't outlive what it points at.** A returned reference may point at anything the function was given a reference to, and all of that stays borrowed, as far as the types allow: an `&int` can't point into a list of strings. A type parameter that stands in no field holds nothing, whatever it is.
3. **Through a `&mut` a function stores a borrow only in a view or in an item of a list, and only one that it was given.** Nothing goes into an `any`. It never stores a borrow of something of its own. Where a `&` outside of a list points, and what a function value holds, never change through a `&mut`, but `[]` and a variant without fields hold nothing, and are assigned through any.

| Instead of | Write |
|---|---|
| `all.push(&x)`, when `all` is a `&mut` and `x` is made here | take `x` as a parameter, or push a copy |
| `h.found = Some(&x)`, when `h` is a `&mut` | give the value back, and set it where `h` has its name |
| `x := self.field`, when `self` is a `&mut` and the field moves | `x := replace(&mut self.field, [])`: leave another value there |
| `shapes.push(View(&x))` with a list of `any` | a type that owns what it holds |

### What a call is given, it may keep
A call that has a `&mut` may put into it what the rest of the call borrows, so `parts.push(piece)` and `words(&text, &mut parts)` leave `parts` borrowing the text. Nothing on the line says so. The signature decides it, and the call may keep nothing at all. This only happens when a view or a list is behind the `&mut`. When a name then stays borrowed longer than you want, give the call a copy.

**The signature counts as it is written.** A map has `set(key: &K, value: V)`. It keeps what the value borrows, and never the `&` to the key, since a `&K` is no `V`. So `m.set("{word}!", word)` is right with a key that is gone after the line. What the key itself borrows is kept when a `K` is a view: the map has a copy of it. A function that gives no reference is only asked: `words.sort_by((a, b) { counts.get(a) > counts.get(b) })` leaves `counts` free. Where a function of its type can stand, it may be kept: `later.push(() { send(&line) })` leaves `line` borrowed until `later` is done with. A type whose `&mut self` method could keep what it is given can't stand behind an interface that has that method, since a call through the interface doesn't know the type.

A function value counts as holding references, since it reads the names around it where they are. So it can't outlive them. That has a cost for a record with a function in it, such as a queue of jobs. The function could read any name, so a method that changes the record is taken to keep all it is given, and `queue.order(&ranks)` leaves `ranks` borrowed until `queue` is done with. Two ways out: give the method a function written in the call, `queue.order((name) { ranks.get(name).or(0) })`, which is only asked, or give it a copy.

A `&str` is a piece or a whole string. Keeping one as a `str`, as `name = word.copy()` with `word: &str` does, and taking what `get` or `last` gives out of a list of strings, copies the bytes.

**A `T` holds no references.** When a generic function is used with a `T` that does, it is checked again, and a refusal names both the use and the line in the function that doesn't fit. A function that gives out a `T` can't test whether that is a reference, as in `T is View(str)`: who calls would not know where it points. What nobody calls by name is checked again too: a `str`, a `<` or a method that `T is Doer` can find. A record with a `&` or a function in it isn't assigned through a `&mut T`: `replace` and `swap` refuse it too. A list, or a view, can be.

**A value can borrow from itself**, as `r.first = Some(&r.all)` does, and then it stays where it is: it can't be moved, or lent whole with `&mut`, since `pop` and `replace` move what they are lent. With a `drop` that could look at the borrow it can't be made at all. A new value can't point into the one that it replaces.

## How long a borrow lasts
**A change ends the borrows in its way, and a name that held one can't be used after it.** A new value makes the name usable again, and frees what only the old one borrowed: after `r = &ys`, `xs` can change. That needs a new value for the whole name, not for one field or item, on every way that leads to the line. In a loop the next round counts as after, so what one round borrows into a name outside is still borrowed in the next. What stands in a value itself stays when its borrow ends: after `p := Parser(&text, 0)` and `text = "x"`, `p.at` can still be read and changed, and `p.text` and all of `p` can't.

A type with a `drop` that can look at the borrow needs it until its block ends. An iterator without a name lives until its loop is done. A value without a name that has such a `drop` goes at the end of its line, or of its `if`, `match` or loop, and keeps what it borrows until then, also when only a number is taken from it.

```refused
main.sn:3:8: cannot borrow `xs` while it is borrowed [borrow.value.busy]
  3 |     xs.push(3)
    |        ^^^^
  borrowed here
    2 |     r := &xs[0]
      |          ^^^^^^
      |     ^ `r` may hold the borrow
  `r` is used later
    4 |     r.copy()
      |       ^^^^
  try: take the value
    2 |     r := xs[0]
```

### A name for a piece of what has none
**When a name is bound to something that points into a value without a name, that value stays until the end of the block**, as if it stood in a line of its own in front. Without such a name it goes at the end of the line, also where it was lent to a place that is assigned or added to, as in `counts.entry(i % 3) += 1`. What a block gives where a `&` is wanted moves out of it and counts the same: `names.set({ y := made(), y }, 1)`. So `x := read().trim()` needs no other name, and `x := { long => read().trim(), "".view() }` neither. Only the values that the result points into stay, and they are dropped after the names, the last one first. In a loop that is the end of each round. `return read().trim()`, a field or an item that would keep the piece, and an assignment to an older name that lives longer are refused: nothing there could hold the value.

A value with a `drop` then goes later than its line. This prints `taken: window` and then `window is free`, since the seat has to be there as long as `seat` can be used:

```
Seat := (name: str, to: &System) {
    drop := (&mut self) { self.to.stdout.print("{self.name} is free") }
}

main := (sys: System) {
    seat := &Seat("window", &sys).name
    sys.stdout.print("taken: {seat}")
}
```

### Methods borrow only the fields they touch
This holds for a call `x.method()` in the file of the type. The method touches fields itself or through other methods of the file. A method that does more with `self` than `self.field` and `self.method()` borrows all of `x`, and so does every call from another file.

```refused
main.sn:3:58: cannot borrow `self` while it is borrowed [borrow.value.busy]
  3 |     show := (&mut self) { for line in &self.lines { self.clear(), print(line) } }
    |                                                          ^^^^^
    |                                       ^^^^^^^^^^^ borrowed here
  `clear` touches `lines` here
    2 |     clear := (&mut self) { self.lines = [] }
      |                                 ^^^^^
```

### Inside one expression
What an expression holds has no name, so it stays borrowed until the expression is done, and what a `for` goes through until the loop is. Things happen from left to right, and what was already looked at stays as it is:

| While this is evaluated | this can't change or move |
|---|---|
| the right side of an operator | the left side, unless it is a number |
| `i` in `xs[i]` | `xs` |
| a later argument, item or field | what the earlier ones borrow |
| the test of a match | the value that is looked at, and what the match took from it |

An argument that is only `&x`, `&mut x` or a name of a moved type is looked at when the call starts, and so is the place in front of a method, such as `xs[i]` in `xs[i].add(xs.len())`. So later arguments can use the name as usual, as long as it doesn't move: `add(&mut x, x.next())` does the same as `x.add(x.next())`. Everything else stays borrowed as the table says.

**Code that may not run isn't relied on.** After `a and b`, a name that `b` moves is gone, and a name that was gone before stays gone, even if `b` gives it a new value. What the test of a match moves is gone for the arms below it.

## Several owners with `Rc`
`Rc(value)` can have many owners. The value is freed with the last one.

| Call | Does |
|---|---|
| `s.copy()` | adds an owner, and costs almost nothing |
| `s.value()` | a `&` to the value, which can be read but not changed |
| `s.swap(other)` | gives the value back in exchange for `other`, or `None` when there is another owner |

A name that holds an `Rc` can still be given another one, with `=` or through a `&mut` to it.
