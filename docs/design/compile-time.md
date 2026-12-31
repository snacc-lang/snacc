# Compile time

`@` means: work this out while compiling. What comes after it is ordinary code.

```
squares := (n: int) -> List(int) {
    mut out: List(int) = []
    for i in 0..n { out.push!(i * i) }
    out
}
last := () -> int { @squares(256)[255] }
```

There is no second language for this, so there are no macros, no templates and no code generators.

## Libraries that look at your types
A JSON library has to go through the fields of a type that it has never seen. In Rust a macro writes that code for each type, in Go a library does it at run time. Here `json.print` is a function with a loop over the fields:

```
listed(T) := (value: &T) -> List(str) {
    mut out: List(str) = []
    for v in @T.variants {
        if not v.has(value) { continue }
        for f in @v.fields { out.push!("{f.name}: {value.@f}") }
    }
    out
}
```

The loop is unrolled while compiling, and each field has its own type in it. You can write a library like that yourself, and read the ones that are there.

An attribute, such as `@json.Key("user-id")` in front of a field, is a value that is attached to it. It does nothing. A library that is interested asks for it.

## Checked once
A generic function is checked where it stands, for any type, and not again for each use. So a mistake shows in the library and not in your program. That is the difference to Zig and to the templates of C++, where the idea of running the same language while compiling is older.

Some things can't be said that way. `Array(int, w * h)` and `Array(int, h * w)` are two different types in generic code, since the compiler compares what is written and proves nothing.

## The same bytes each time
Code that runs while compiling has no `System`. It can't read a file, look at the clock or ask the network. The same sources give the same program, on every machine and every day, and building one from a stranger does nothing to yours.
