# Types of values

## `type.value.mismatch`
A value of another type is needed.

```
f := (n: int) -> bool { if n { return True }, False }
```

## `type.value.unclear`
The type of a value cannot be worked out.

```
main := () { xs := [], _ = xs }
```

## `type.value.found`
A value stands where a type is needed.

```
Mod(p: int) := (n: int)
f(n: int) := (m: Mod(n)) -> n { 1 }
```

## `type.variant.unclear`
A variant is written without its type where none is expected.

```
main := () { x := .new(), _ = x }
```

## `type.operand.mismatch`
Both sides of an operator have different types.

```
f := (n: int, x: f64) -> f64 { n * x }
```

## `type.operand.equality`
The type cannot be compared.

```
same(T) := (a: &T, b: &T) -> bool { a == b }
```

## `type.operand.integer`
An integer is needed.

```
f(T: Integer) := (a: T) -> T { a }
g := () { _ = f("x") }
```

## `type.operand.number`
A number is needed.

```
main := () { _ = u8("7") }
```

## `type.operand.float`
A float is needed, or has no such operator.

```
main := () { x := 1.5, _ = x % 2 }
```

## `type.operand.unsigned`
A number without a sign is negated.

```
f := (a: u8) -> u8 { -a }
```

## `type.operator.unknown`
The type has no such operator.

```
f := (t: str) -> str { -t }
```

## `type.operator.shape`
The operator of a type takes the wrong number of values.

```
V := (x: int) { + := (self, a: V, _b: V) -> V { a } }
f := (a: V) -> V { a + a }
```

## `type.function.parameters`
A function takes another number of values than is needed.

```
use std.lists
main := () { _ = [1].map((x, y) { x + y }) }
```

## `type.function.builtin`
A function of the machine is used as a value.

```
main := () { both: (int, int) -> int = bits.and, _ = both }
```

## `type.tuple.expected`
A tuple is taken apart that is none.

```
f := (n: int) -> int { (a, b) := n, a + b }
```

## `type.value.size`
A record or a tuple is too large for the stack.

```
a := (1, 1, 1, 1, 1, 1, 1, 1)
b := (a, a, a, a, a, a, a, a)
c := (b, b, b, b, b, b, b, b)
d := (c, c, c, c, c, c, c, c)
e := (d, d, d, d, d, d, d, d)
f := (e, e, e, e, e, e, e, e)
g := (f, f, f, f, f, f, f, f)
h := (g, g, g, g, g, g, g, g)
main := (sys: System) { sys.stdout.print("{h}") }
```

## `type.value.module`
The name of a module stands where a value is wanted. What is in it is one.

```
use std.lists
main := () { _ = lists }
```

## `type.value.none`
Every value of this type would need another one first, so there is none.

```
Chain := (next: Chain)
```

## `type.function.made`
The name of the type of a function makes no value. A function or a closure is one.

```
Step := (int) -> int
f := () { _ = Step(1) }
```

## `type.view.piece`
A `View` is asked of what has no pieces.

```
f := (one: View(int)) {}
```
