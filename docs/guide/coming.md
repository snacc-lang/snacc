# From Rust, Go, Python or C

What you would write there, and what you write here. The [tour](../tour.md) shows each in a program.

```
use std.maps
use std.strings

Task := (title: str, count: int) {
    line := (&self) -> str { "{self.title}: {self.count}" }
}
main := (sys: System) {
    mut seen: maps.Map(str, int) = maps.Map.new()
    for word in "tea milk tea".words() { seen.entry!(word, 0) += 1 }
    for (title, count) in seen.pairs() { sys.stdout.print("{Task(title, count).line()}") }
}
```
```output
tea: 2
milk: 1
```

## Everywhere
| You want | Write |
|---|---|
| a new name, and one that changes | `x := 1`, `mut x := 1`, then `x = 2` |
| a value chosen by a condition | `{ a < b => a, b }`. An `if` has no value |
| to leave a function early | `n < 0 => 0`, or `return` |
| to join strings | `"{a}{b}"`. There is no `+` on strings |
| to print | `sys.stdout.print("n is {n}")`, with `sys` from `main` |
| to count | `for i in 0..n { }` |
| to loop until you leave | `while { }` and `break` |

## From Rust
| In Rust | In snacc |
|---|---|
| `let`, `let mut` | `x :=`, `mut x :=` |
| `struct`, `enum`, `impl` | `P := (x: int)`, `E := A \| B(int)`, and a [block of methods](../language/types.md#methods) |
| `match v { Some(x) => .. }` | `v is { Some(x) => .. }` |
| `Some(n) if n > 0 =>` | `Some(n) and n > 0 =>` |
| `loop { }` | `while { }` |
| `field: &str` | `field: str`. A `str` never changes, so copying one is only a count |
| `unwrap_or`, `clone`, `contains` | `or`, `copy`, `has`, which a `str` gets from [`std.strings`](../library/text/strings.md) |
| `if let Some(x) = v` | `if v is Some(x) { }` |
| `let Some(x) = v else { return };` | `Some(x) := v else => return` |
| `trait` | [`interface`](../language/interfaces.md). A type fits without `impl` |
| lifetimes | none are written: [ownership](../design/ownership.md) |
| `&mut` in a struct field | not possible. Keep an index, or give the value back |
| `macro_rules!`, derive | code that runs [while compiling](../language/reflection.md) |
| `Vec`, `HashMap`, `String` | `List`, [`maps.Map`](../library/collections/maps.md), `str` |
| `Arc<Mutex<T>>` | [`sys.tasks.shared`](../library/concurrency/tasks.md#tasksshared) |
| `?` with `From` | `?` converts nothing: [`map_err`](../language/errors.md#-passes-an-error-on) |
| `wrapping_add` | `+%`. `+` panics on overflow, in every build |

## From Go
| In Go | In snacc |
|---|---|
| `x, err := f()` and `if err != nil` | `x := f()?`, where `f` returns a [`Result`](../language/errors.md) |
| `nil` | `Option`: `Some(x)` or `None` |
| `go f()`, `sync.WaitGroup` | `for done in sys.tasks.over(&items, 8, work) { }` |
| channels | [`tasks.Queue`](../library/concurrency/tasks.md#tasksqueue) |
| `defer file.Close()` | nothing: a value is closed at the end of its block |
| exported by a capital letter | `pub` |
| `go.mod` | [`package.sn`](../tools/packages.md) |

## From Python
| In Python | In snacc |
|---|---|
| `len(xs)` | `xs.len()` |
| `print("n is", n)`, `f"{x:.2f}"` | `print("n is {n}")`, `"{x.fixed(2)}"` |
| `s.ljust(8)`, `s.rjust(8)` | `s.pad_end(8)`, `s.pad_start(8)`, of [`std.strings`](../library/text/strings.md) |
| `for k, v in d.items()` | `for (k, v) in d.pairs()` |
| `[f(x) for x in xs if p(x)]` | `xs.filter(p).map(f)`, with [`use std.lists`](../library/collections/lists.md) |
| `dict`, `set` | [`maps.Map`, `maps.Set`](../library/collections/maps.md) |
| `raise`, `try`, `except` | [`Result` and `?`](../language/errors.md) |
| `b = a` for a list | moves it. `a.copy()` makes a second list |
| duck typing | [interfaces](../language/interfaces.md), checked while compiling |
| `asyncio` | [`sys.tasks`](../library/concurrency/tasks.md). No function is `async` |

## From C
| In C | In snacc |
|---|---|
| `malloc`, `free` | nothing: each value has [one owner](../language/references.md) |
| `int *p` | `&x` to read, `&mut x` to change |
| `NULL` | `None` |
| `enum` with a `union` | a [variant type](../language/types.md), which you can't read wrongly |
| `#include` | [`use`](../language/modules.md) |
| `#define`, `const` | a definition of a file, worked out while compiling |
| `<<`, `&`, `^` | `bits.shl`, `bits.and`, `bits.xor` |
| calling a C library | [`std.c`](../library/system/c.md) |

If you write a word that another language has, such as `let`, `fn` or `match`, the compiler says what to write here.
