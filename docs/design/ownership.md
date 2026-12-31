# Ownership

snacc frees memory without a garbage collector and without you calling `free`. Each value has one owner, and it goes when the owner goes. You can lend it with `&`, or with `&mut` to somebody who may change it.

```
longest := (names: &List(str)) -> str {
    mut out := ""
    for name in names { if name.len() > out.len() { out = name } }
    out
}
demo := () -> str {
    names := ["ann", "benjamin"]
    longest(&names)
}
```

That is Rust's idea, and it's a good one. What people struggle with in Rust are mostly the parts around it, so those are where snacc is different.

## No lifetimes in signatures
A function that returns a reference can return any part of what it was lent. The compiler takes that as the rule: as long as you hold the result, everything it could point into stays borrowed. So there is nothing to write down.

The price is a refusal now and then for a program that would have been fine. The signature could have said more, and it doesn't. We think that is the better deal, since most functions borrow from one argument anyway.

## A `&mut` stands alone
It can be a parameter, a name or a result, and never a field, an item of a list or a type argument. Values that hold a `&mut` need rules of their own for copies, for generic code, for loops and for `any`, and we kept finding ways around each of them. Without them there are three rules, and they fit on [one page](../language/references.md#the-three-rules).

## A borrow ends when nobody needs it
```
demo := () -> int {
    mut xs := [1, 2, 3]
    first := &xs[0]
    n := first.copy()
    xs.push!(n)
    xs.len()
}
```

`first` is still in scope at the `push!`, but nobody looks at it after that, so this compiles. If you do use it later, the refusal shows the change and the use.

In the file of a type, a method borrows only the fields that it touches. The compiler works that out from the body. From other files a method borrows the whole value, so changing a body never breaks a program somewhere else.

## Copies you can see
Numbers, `str` and small records of them are copied without a word. A list moves, and `xs.copy()` makes a second one. If a line is expensive, you can see it there.

A `str` is shared and never changes, so copying one is only a count. That is slower than Rust's `&str` in some loops, and a lot easier to live with.

## What it can't do well
Graphs and cycles. `Rc` gives a value several owners, and a cycle of them would never go away. Use places in a list for now.
