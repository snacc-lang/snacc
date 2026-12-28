# Functions

A function is a value: parameters, what it gives, and a block.

```
add = (a: Int, b: Int) -> Int { a + b }
greet = (system: System, name: Text) { system.out.print("hello {name}\n") }
```

Without `->`, it gives `()`. Its type is written `(Int, Int) -> Int`. Functions can call themselves and each other.

## Calls
`add(1, 2)` or `add(a = 1, b = 2)`. Named values come after unnamed ones. Names work where the function itself is known; a function that was passed along has only its type, `(Int, Int) -> Int`, and that has no names. Every parameter gets a value; there are no defaults and no two functions share a name.

## The dot
`x.name` looks in one order: a module's definition, then a part of the value, then a function of its type. A function of the type is called on `x`: `c.twice()`. References are followed on the way.

The dot lends `x` as the function asks: `&self` reads it, `&var self` changes it. **Only a name ending in `!` can change what stands left of the dot.** The arguments are worked out before `x` is lent, so `xs.push!(xs.size())` is fine.

## Surrounding names
A function written in a block can read the names around it. It holds references to them, so it follows the rules for [references](references.md). To change something, it needs a `&var` parameter.

```
above = (xs: &List(Int), limit: Int) -> Int { count_if(xs, (x: Int) -> Bool { x > limit }) }

count_if = (xs: &List(Int), keep: (Int) -> Bool) -> Int {
    var n = 0
    loop x in xs { if keep(x) { n := n + 1 } }
    n
}
```

## The outside world
A program starts at `main` and is handed everything it may touch. A function can print or read a file only if it was given the means, so its first line tells what it can do.

```
main = (system: System) -> Int {
    system.out.print("hello\n")
    0
}
```

`main` gives the exit code.
