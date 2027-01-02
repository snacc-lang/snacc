# Borrows

What a call keeps of what it is given, and how long a borrow lasts. The rules that these follow from are on [references](references.md#the-three-rules).

## What a call is given, it may keep
A call that has a `&mut` may put into it what the rest of the call borrows, so `parts.push(piece)` and `words(&text, &mut parts)` leave `parts` borrowing the text. Nothing on the line says so. The signature decides it, and the call may keep nothing at all. This only happens when a view or a list is behind the `&mut`. When a name then stays borrowed longer than you want, give the call a copy.

**The signature counts as it is written.** A map has `set(key: &K, value: V)`. It keeps what the value borrows, and never the `&` to the key, since a `&K` is no `V`. So `m.set("{word}!", word)` is right with a key that is gone after the line. What the key itself borrows is kept when a `K` is a view: the map has a copy of it. A function that gives no reference is only asked: `words.sort_by((a, b) { counts.get(a) > counts.get(b) })` leaves `counts` free. Where a function of its type can stand, it may be kept: `later.push(() { send(&line) })` leaves `line` borrowed until `later` is done with. A type whose `&mut self` method could keep what it is given can't stand behind an interface that has that method, since a call through the interface doesn't know the type.

A function value counts as holding references, since it reads the names around it where they are. So it can't outlive them. That has a cost for a record with a function in it, such as a queue of jobs. The function could read any name, so a method that changes the record is taken to keep all it is given, and `queue.order(&ranks)` leaves `ranks` borrowed until `queue` is done with. Two ways out: give the method a function written in the call, `queue.order((name) { ranks.get(name).or(0) })`, which is only asked, or give it a copy.

A `&str` is a piece or a whole string. Keeping one as a `str`, as `name = word.copy()` with `word: &str` does, and taking what `get` or `last` gives out of a list of strings, copies the bytes.

**A `T` holds no references.** When a generic function is used with a `T` that does, it is checked again, and a refusal names both the use and the line in the function that doesn't fit. A function that gives out a `T` can't test whether that is a reference, as in `T is View(str)`: who calls would not know where it points. What nobody calls by name is checked again too: a `str`, a `<` or a method that `T is Doer` can find. A record with a `&` or a function in it isn't assigned through a `&mut T`: `replace` and `swap` refuse it too. A list, or a view, can be.

**A value can borrow from itself**, as `r.first = Some(&r.all)` does, and then it stays where it is: it can't be moved, or lent whole with `&mut`, since `pop` and `replace` move what they are lent. With a `drop` that could look at the borrow it can't be made at all. A new value can't point into the one that it replaces.

## How long a borrow lasts
**A change ends the borrows in its way, and a name that held one can't be used after it.** A new value makes the name usable again, and frees what only the old one borrowed: after `r = &ys`, `xs` can change. That needs a new value for the whole name, not for one field or item, on every way that leads to the line. In a loop the next round counts as after, so what one round borrows into a name outside is still borrowed in the next. A tuple or a record that is written out, as `p := P(&xs, &ys)`, knows which field borrows what: when `xs` changes, `p.b` can still be read, until something else is put into `p` or lent a `&mut` of it. What stands in a value itself stays when its borrow ends: after `p := Parser(&text, 0)` and `text = "x"`, `p.at` can still be read and changed, and `p.text` and all of `p` can't.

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
