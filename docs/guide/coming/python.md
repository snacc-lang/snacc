# From Python

A chain takes the place of a comprehension. It compiles to one loop.

```python
def long(names: list[str]) -> list[str]:
    return [
        name.upper()
        for name in names
        if len(name) > 3
    ]
```
```
use std.(lists, strings)

long := (names: &List(str)) -> List(str) {
    names.filter((name) { name.len() > 3 })
        .map((name) { name.upper() })
}
```

An error is a value and not an exception, so the signature says that there can be one.

```python
def age(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        return 0
```
```
age := (text: str) -> int {
    int.parse(text).or(0)
}
```

| In Python | In snacc |
|---|---|
| `len(xs)` | `xs.len()` |
| `f"{x:.2f}"` | `"{x.fixed(2)}"` |
| `dict`, `set` | [`maps.Map`, `maps.Set`](../../library/collections/maps.md) |
| `b = a` for a list | moves it. `a.copy()` makes a second one |
| `raise`, `try` | [`Result` and `?`](../../language/errors.md) |
| duck typing | [interfaces](../../language/interfaces.md), checked while compiling |
| `asyncio` | [`sys.tasks`](../../library/concurrency/tasks.md). No function is `async` |
