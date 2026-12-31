# Reflection

Generic code can ask what a type parameter stands for, and go through its variants and fields. It is all decided while compiling: what does not hold is not in the program.

## Which type it is
`T is` tests a type like `value is` tests a value. What stands behind it is written like a type, and a capital name that is new there gets a name for what is in that place.

```
size(T) := (value: &T) -> int {
    T is {
        int => 8
        str => value.len()
        List(I) => { mut sum := 0, for item in value { sum = sum + size(item) }, sum }
        Integer => int(value)
        _ => panic("{T.name} has no size")
    }
}
```

- In its arm, `T` *is* that type: `value` is an `int` in the first one, and can be added to.
- An interface holds for every type that fits it.
- `_` leaves a part open: `T is List(_)`. It stands only in such a test.
- A number of a type is found too: in the arm of `Array(I, n)`, `n` is the length.
- What has `drop!` is never recognized. A file or a directory is a right, and a function can do with it what its parameters say and no more: `T is fs.Dir` is refused, and `T is fs.Writer` does not hold for one.
- `T is int` is a `bool`, for `if`, `and`, `or`, `not` and arms of a block.
- The first arm that holds is taken, and the last one has to be `_`. An arm that never is, since one above holds for all of its types, is refused.
- What only an arm knows stays in it. A list outside of it cannot get items of type `I`.

A function is checked once, for any `T`, with every arm. So a mistake in an arm is found although nothing uses it.

`T.name` is the name of the type as a `str`, and `T.drops` says whether it has a `drop!` of its own. What is bound by `Integer` also has `T(n)`, `T.from(n)`, `T.truncate(n)`, `T.min()` and `T.max()`.

## What it is made of
`T.variants` are the variants of a type and `v.fields` the fields of one. A loop over them has an `@`, since it is written out while compiling, once for each.

```
// The names and values of all fields.
listed(T) := (value: &T) -> List(str) {
    mut out: List(str) = []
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
| `T.variants.len()`, `v.fields.len()` | how many there are |
| `v.sealed` | whether it has fields that this file cannot see |
| `v.has(&value)` | whether the value is this variant |
| `v.attr()`, `f.attr()`, `T.attr()` | the [attribute](#attributes) of the type that is expected |
| `f.default()` | what it gets when it is left out, an `Option` |
| `value.@f` | the field `f` of the value, a place like `value.x` |
| `v.new(for f in @v.fields { ... })` | a new value, the block gives each field |

A record is a type of one variant. So is a tuple, whose variant has no name. An integer, a `str`, a list, an `Rc`, a function and an `any` have no variants.

A type can be asked by its name too: `Kind.variants`, `Kind.name`, `Kind.attr()`. When it has a function of that name, that one is meant. A type with type parameters is one only together with them, so there it takes a `T` that stands for the whole.

Every round has types of its own: `value.@f` is an `int` in one and a `str` in the next. `break`, `continue` and `return` work as in any loop.

`value.@f` panics when the value is another variant, with the code `variant.field.other`. Ask `v.has` first.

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

## Attributes
An `@` in front of a type, a variant, a field or a function of a file attaches a value to it. It is any value, of any type that you define, and it does nothing by itself.

```
Short := (letter: u8)
Help := (text: str)

@Help("copies files")
Options := (
    @Help("say every name")
    @Short('v')
    verbose: bool = False
    @Short('n') limit: int = 10
)

// The letter of each field that has one.
letters(T) := (_: &T) -> List(u8) {
    mut out: List(u8) = []
    for v in @T.variants { for f in @v.fields { if f.attr() is Some(Short(letter)) { out.push!(letter) } } }
    out
}
```

`f.attr()` gives an `Option`, and which attribute it is follows from the type that is expected: `Some(Short(letter))` asks for a `Short`. So there is one of each type in a place, and a library never sees those of another one by accident. `T.attr()` and `v.attr()` read those of a type and a variant.

It is worked out while compiling, like everything behind an [`@`](compile.md), and sees what its file defines.

`f.default()` is an `Option` too: what the field gets when a call leaves it out.

## The functions of a module
`m.functions` are the functions that other files can name in the module `m`, in the order of the file. A loop over them is written out like one over variants.

```parts
use commands

// The commands that say what they do.
listed := () -> List(str) {
    mut out: List(str) = []
    for f in @commands.functions { if f.attr() is Some(commands.Help(text)) { out.push!("{f.name}: {text}") } }
    out
}
```

| Written | Is |
|---|---|
| `f.name` | its name |
| `f.attr()` | its attribute of the type that is expected |
| `f.value()` | the function, when it is of the type that is expected |
| `m.functions.len()` | how many there are |

`f.value()` is `None` for a function of another type, and for one with type parameters. A function without `pub` is not among them, and neither is one that the module only names again.

## What stays closed
A field with `priv` is not in `v.fields` outside of its file, `v.sealed` says that there is one, and `v.new` is refused for a type that has one. So nobody can make a capability this way.

Nobody sees through an `any`: which type stands behind it is not known while compiling.
