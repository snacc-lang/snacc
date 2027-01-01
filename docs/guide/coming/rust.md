# From Rust

An `enum` with its `impl` is one definition, and `is` takes the place of `match`.

```rust
enum Shape {
    Circle(f64),
    Square(f64),
}

impl Shape {
    fn area(&self) -> f64 {
        match self {
            Shape::Circle(r) => 3.14 * r * r,
            Shape::Square(a) => a * a,
        }
    }
}
```
```
Shape := Circle(f64) | Square(f64) {
    area := (&self) -> f64 {
        self is {
            Circle(r) => 3.14 * r * r
            Square(a) => a * a
        }
    }
}
```

What takes a value apart also stands in a condition, and a guard is an `and`.

```rust
fn first(xs: &[i64]) -> i64 {
    let Some(x) = xs.first() else {
        return 0;
    };
    match x {
        n if *n % 2 == 0 => n / 2,
        n => *n,
    }
}
```
```
first := (xs: &List(int)) -> int {
    Some(x) := xs.get(0) else => return 0
    x % 2 == 0 => x / 2
    x
}
```

A type fits an [interface](../../language/interfaces.md) when it has the methods. Nobody writes an `impl` for it.

```rust
trait Named {
    fn name(&self) -> String;
}

struct Cat {
    age: i64,
}

impl Named for Cat {
    fn name(&self) -> String {
        "cat".to_string()
    }
}

fn greet(one: &impl Named) -> String {
    format!("hello {}", one.name())
}
```
```
Named := interface {
    name: (&self) -> str
}

Cat := (age: int) {
    name := (&self) -> str { "cat" }
}

greet(T: Named) := (one: &T) -> str {
    "hello {one.name()}"
}
```

| In Rust | In snacc |
|---|---|
| `Vec`, `String` | `List`, `str` |
| `HashMap` | [`maps.Map`](../../library/collections/maps.md) |
| `Arc<Mutex<T>>` | [`sys.tasks.shared`](../../library/concurrency/tasks.md#tasksshared) |
| `clone`, `contains` | `copy`, `has` |
| `unwrap_or` | `or` |
| `loop { }` | `while { }` |
| `wrapping_add` | `+%`. `+` panics on overflow, in every build |

- Nobody writes [lifetimes](../../design/ownership.md). A field can't hold a `&mut`: keep an index, or give the value back.
- A `str` never changes, so a field is a `str` and not a `&str`. Copying one is only a count.
- `?` converts nothing. [`map_err`](../../language/errors.md#-passes-an-error-on) does.
- What a macro or a derive would do is code that runs [while compiling](../../language/reflection.md).
