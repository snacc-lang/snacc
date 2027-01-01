# Iterators

A `for` takes any value with a `next!` that returns an `Option`. It may keep references to what it still has to visit:

```test
Node := (name: str, below: List(Node))
Walk := (left: List(&Node)) {
    next! := (&mut self) -> Option(&str) {
        node := self.left.pop!()?
        for one in &node.below { self.left.push!(one) }
        Some(&node.name)
    }
}
test "a walk through a tree" {
    tree := Node("home", [Node("music", []), Node("code", [Node("snacc", [])])])
    mut seen: List(str) = []
    for name in Walk([&tree]) { seen.push!(name.copy()) }
    seen == ["home", "code", "snacc", "music"]
}
```

## `@Steps`: your own method without the list
Put `@Steps(each)` in front of a method that returns a list. A `for` directly over a call of it then calls the function `each` instead, with the value and the arguments of the method. Any other call returns the list.

```
Count := (left: int)
Count {
    pub next! := (&mut self) -> Option(int) {
        self.left == 0 => None
        self.left -= 1
        Some(self.left)
    }
}
Below := (end: int)
Below {
    @Steps(counted)
    pub down := (&self) -> List(int) {
        mut out: List(int) = []
        for one in counted(self) { out.push!(one) }
        out
    }
}
counted := (below: &Below) -> Count { Count(below.end) }

total := (below: &Below) -> int {
    mut sum := 0
    for one in below.down() { sum += one }
    sum
}
```

- The method takes `&self` and returns a `List(T)`.
- `each` takes a `&` of the same type and the same arguments, and returns something with `next!` that gives `T`.
- It has to give the items of the list, in the same order.
- A type with type parameters, or a method with its own, can't have `@Steps`.
