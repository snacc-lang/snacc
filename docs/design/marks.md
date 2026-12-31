# Marks

Some signs in snacc are there for the reader. The compiler could work most of them out by itself.

```
Counter := (seen: int) {
    add! := (&mut self) { self.seen += 1 }
}
raise := (count: &mut int) { count += 1 }
demo := () -> int {
    mut counter := Counter(0)
    counter.add!()
    mut n := 1
    raise(&mut n)
    counter.seen + n
}
```

| Mark | Says |
|---|---|
| `mut` | this name gets another value later |
| `&mut n` | this call may change `n` |
| `counter.add!()` | this call may change `counter` |
| `f()?` | the function can end here with an error |
| `xs.copy()` | this makes a second list, and costs what that costs |

So when you read a function and ask where a value changes, you can search for it.

## Why `!` is only for methods
Everywhere else the `&mut` stands in the call. In front of a dot there is no room for one, so `counter.add()` would hide the change. The `!` puts it back. A function without `&mut self` has no `!`, however much it does, since a mark that means two things means nothing.

Ruby and Julia have the `!` as a habit. Here the compiler asks for it.

## Why `mut` is on the name that changes
Most names never change, so the rare case is the one that is written out. If you add a `mut` that nothing needs, `snacc check` tells you.

## `:=` and `=`
`:` brings a new name, and `=` gives a value. `count := 1` is new, `count = 2` changes one that is there, and `count: u8 = 1` is new with its type. A misspelled name is then an error and no new variable. Fields, parameters and definitions of a file look the same, so there is one form to learn. It's the one from Jai and Odin.
