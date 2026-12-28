# Reflection

Generic code can ask what a type parameter stands for, and go through its variants and fields. It is all decided while compiling: what does not hold is not in the program.

## Which type it is
`T is` tests a type like `value is` tests a value. What stands behind it is written like a type, and a capital name that is new there gets a name for what is in that place.

```
size(T) := (value: &T) -> int {
    T is {
        int => 8
        str => value.len()
        List(I) => { var sum := 0, for item in value { sum = sum + size(item) }, sum }
        Integer => int(value)
        _ => panic("{T.name} has no size")
    }
}
```

- In its arm, `T` *is* that type: `value` is an `int` in the first one, and can be added to.
- An interface holds for every type that fits it.
- `T is int` is a `bool`, for `if`, `and`, `or`, `not` and arms of a block.
- The first arm that holds is taken, and the last one has to be `_`.
- What only an arm knows stays in it. A list outside of it cannot get items of type `I`.

A function is checked once, for any `T`, with every arm. So a mistake in an arm is found although nothing uses it.

`T.name` is the name of the type as a `str`. What is bound by `Integer` also has `T(n)`, `T.from(n)`, `T.truncate(n)`, `T.least()` and `T.most()`.

## What it is made of
`T.variants` are the variants of a type and `v.fields` the fields of one. A loop over them has an `@`, since it is written out while compiling, once for each.

```
// The names and values of all fields.
listed(T) := (value: &T) -> List(str) {
    var out: List(str) = []
    for v in @T.variants {
        if not v.has(value) { continue }
        for f in @v.fields { out.push!("{f.name}: {value.@f}") }
    }
    out
}
```

| Written | Is |
|---|---|
| `v.name`, `f.name` | its name, and `""` when it has none |
| `v.has(&value)` | whether the value is this variant |
| `value.@f` | the field `f` of the value, a place like `value.x` |
| `v.new(for f in @v.fields { ... })` | a new value, the block gives each field |

A record is a type of one variant. So is a tuple, whose variant has no name. An integer, a `str`, a list, an `Rc`, a function and an `any` have no variants.

Every round has types of its own: `value.@f` is an `int` in one and a `str` in the next. `break`, `continue` and `return` work as in any loop.

`value.@f` panics when the value is another variant, with the code `variant.other`. Ask `v.has` first.

```
// A value of any type, with nothing in it.
empty(T) := () -> T {
    T is int => 0
    T is str => ""
    T is List(I) => []
    for v in @T.variants { return v.new(for f in @v.fields { empty() }) }
    panic("there is no empty {T.name}")
}
```

## What stays closed
A field that starts with `_` is not in `v.fields` outside of its file, and `v.new` is refused for a type that has one. So nobody can make a capability this way.

Nobody sees through an `any`: which type stands behind it is not known while compiling.
