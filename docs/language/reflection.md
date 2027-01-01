# Reflection

Generic code can ask what a type parameter stands for, and go through its variants and fields. Use it to write a function once that works for any type. It is all decided at compile time, and what doesn't hold isn't in the program.

```
// The names and values of all fields.
listed(T) := (value: &T) -> List(str) {
    mut out: List(str) = []
    for v in @T.variants {
        if not v.has(value) { continue }
        for f in @v.fields { out.push("{f.name}: {value.@f}") }
    }
    out
}
```

## Testing which type it is
`T is` tests a type like `value is` tests a value. What follows is written like a type, and a new capital name there names what is in that place.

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

- In its arm, `T` *is* that type: `value` is an `int` in the first one, and you can add to it.
- An interface holds for every type that fits it. A method counts only where the file that asks, or the one of the interface, may call it.
- An interface can have names too: where `T is Listed(I)` holds, `I` is what the functions of `T` say. One that would be a borrow, like the `&int` of `Option(&int)`, doesn't hold.
- `_` leaves a part open: `T is List(_)`. It only works in such a test.
- `T is (A, B)` is for a tuple without names. One with names is another type: `T is (x: A, y: B)`.
- A number in a type is found too: in the arm of `Array(I, n)`, `n` is the length.
- `T is int` is a `bool`, so you can use it with `if`, `and`, `or`, `not` and in the arms of a block.
- The first arm that holds is taken, and the last one has to be `_`. An arm that can never be taken, since one above holds for all of its types, is refused.
- What only an arm knows stays in it: a list outside it can't take items of type `I`.
- **A right is never recognized**, and neither is what may lead to one. That is a type with `drop`, a function, an `any`, and every type that reaches one of these through a field, a `&`, a list or an `Rc`. `T is fs.Dir` and `T is &fs.Dir` are refused, and `T is fs.Writer` doesn't hold for a directory or for your own type around one. An interface that asks for nothing but `str`, `<`, `==` or `hash` still does. So a function can't get more out of a `&fs.Reader` than reading, whatever its caller put behind it.

A function is checked once, for any `T`, with every arm. So a mistake in an arm is found even if nothing uses it.

`T.name` is the name of the type as a `str`, and `T.drops` says whether it has a `drop` of its own. A `T` bound by `Integer` also has `T(n)`, `T.from(n)`, `T.truncate(n)`, `T.min()` and `T.max()`.

## Variants and fields
`T.variants` are the variants of a type and `v.fields` the fields of one. A loop over them needs an `@`, since it is written out at compile time, once for each.

| Written | Is |
|---|---|
| `v.name`, `f.name` | its name, and `""` when it has none |
| `T.variants.len()`, `v.fields.len()` | how many there are |
| `v.sealed` | whether it has fields that this file can't see |
| `v.has(&value)` | whether the value is this variant |
| `v.attr()`, `f.attr()`, `T.attr()` | the [attribute](#attributes) of the type that is expected |
| `f.default()` | what the field gets when a call leaves it out, an `Option` |
| `value.@f` | the field `f` of the value, a place like `value.x` |
| `v.new(for f in @v.fields { ... })` | a new value, where the block gives each field |

- A record is a type with one variant. A tuple is too, and its variant has no name. An integer, a `str`, a list, an `Rc`, a function and an `any` have no variants.
- You can ask a type by its name too: `Kind.variants`, `Kind.name`, `Kind.attr()`. If it has a function of that name, the function is meant. A generic type is a type only with its parameters, so use a `T` that stands for the whole.
- Each round of the loop has its own types: `value.@f` is an `int` in one and a `str` in the next. `break`, `continue` and `return` work as in any loop.
- `value.@f` panics with `variant.field.other` when the value is another variant, so ask `v.has` first.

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
An `@` in front of a type, a variant, a field or a function of a file attaches a value to it. The value can be of any type that you define, and does nothing by itself.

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
    for v in @T.variants { for f in @v.fields { if f.attr() is Some(Short(letter)) { out.push(letter) } } }
    out
}
```

`f.attr()` gives an `Option`, and the expected type decides which attribute it is: `Some(Short(letter))` asks for a `Short`. So each place has one attribute of each type, and a library never sees another library's by accident. `T.attr()` and `v.attr()` read those of a type and a variant.

Attributes are evaluated at compile time, like everything behind an [`@`](compile.md), and see what their file defines.

## Functions of a module
`m.functions` are the functions of the module `m` that this file can name, in the order of `m`. A loop over them is written out like one over variants.

```parts
use commands

// The commands that say what they do.
listed := () -> List(str) {
    mut out: List(str) = []
    for f in @commands.functions { if f.attr() is Some(commands.Help(text)) { out.push("{f.name}: {text}") } }
    out
}
```

| Written | Is |
|---|---|
| `f.name` | its name |
| `f.attr()` | its attribute of the type that is expected |
| `f.value()` | the function, when it is of the type that is expected |
| `m.functions.len()` | how many there are |

`f.value()` is `None` for a function of another type, and for one with type parameters. So it is when you ask for a function that takes a `T`, and `T` stands for [a right](#testing-which-type-it-is). `attr()` does the same. Functions without `pub` are not listed, and neither are second names for a function from elsewhere.

## What stays closed
A field with `priv` is not in `v.fields` outside its file. `v.sealed` says that there is one, and `v.new` is refused for a type that has one. So nobody can make a capability this way.

Nobody can see through an `any`, since the type behind it isn't known at compile time.
