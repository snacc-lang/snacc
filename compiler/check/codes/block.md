# Blocks

## `block.value.missing`
A block gives no value where one is needed.

```
f := (n: int) -> int { n > 1 => 5 }
```

## `block.arm.value`
An arm gives a value in a block that has none.

```
f := (n: int) {
    n > 1 => 5
    ()
}
```

## `block.line.unused`
A value is not used.

```
f := (x: int) { x + 1 }
```

## `block.line.unreachable`
The line can never run.

```
f := () -> int {
    return 1
    2
}
```

## `loop.leave.outside`
`break` or `continue` stands outside of a loop.

```
main := () { break }
```

## `compile.value.late`
What stands behind an `@` uses something that is only known when the program runs.

```
f := (n: int) -> int { @(n + 1) }
```

## `compile.value.failed`
It panics, never ends, or takes too much memory.

## `compile.value.circle`
A value is needed to work itself out.

```
A := B
B := A
```

## `compile.value.kept`
What came out cannot stand in a program.

```
main := () { _ = @Rc(3) }
```

## `compile.mark.needless`
An `@` stands in front of a value of a file, which is worked out while compiling anyway.

```
double := (n: int) -> int { n * 2 }
size := @double(4)
main := () { _ = size }
```
