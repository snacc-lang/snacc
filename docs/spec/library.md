# Library

These names come from `core`, which every file can see. Nothing else is there before you write it.

| Name | Meaning |
|---|---|
| `Int` `Byte` `Text` `List(T)` | see [values](values.md) |
| `Bool = True \| False` | the value of a condition |
| `Option(T) = Some(T) \| None` | something that may be missing |
| `Result(T, E) = Ok(T) \| Err(E)` | something that may fail, and why |
| `Shared(T)` | a value with several owners |
| `System` | what `main` is given |
| `Copy` | interface: `copy: (&self) -> Self` |
| `Ordered` | interface: `less: (&self, other: &Self) -> Bool` |
| `Show` | interface: `text: (&self) -> Text` |
| `stop(message: Text)` | stops the program with a message; like `return`, it stands where any value can |

| On | Functions |
|---|---|
| every type without a `&var` inside | `x.copy()` |
| `Int` | `n.text()`, `n.byte() -> Option(Byte)`, `n.less(&m)` |
| `Byte` | `c.text()` (as a number), `c.int()`, `c.less(&d)` |
| `Bool` | `b.text()` |
| `Text` | `t.text()`, `t.size()` in bytes, `t.get(i) -> Option(Byte)`, `t[i]`, `t.part(from, to)`, `t.less(&u)` byte by byte |
| `List(T)` | `xs.size()`, `xs.get(i)`, `xs[i]`, `xs.push!(item)`, `xs.pop!() -> Option(T)`, `xs.with(item) -> List(T)`, which takes the list and gives it back one longer |
| `List(Byte)` | `xs.text() -> Text` |

`xs.get(i)` follows "looking inside": it gives `Option(T)` when `T` is copied and `Option(&T)` when it moves. `t.part(from, to)` runs up to, not including, `to`, and stops the program outside the text. It copies its bytes, so a small part never keeps a large text in memory.

`bits` works on the 64 bits of an `Int`: `both` (and), `either` (or), `differ` (xor), `flip` (not), `shift_left`, `shift_right`, `add`, `subtract`, `multiply`. Results wrap around. `shift_right` fills with zeros. A shift outside 0 to 63 stops the program.

`System` has `out` and `error`, each with `print(text: Text)` and `write(bytes: &List(Byte))`, and `input` with `read() -> List(Byte)`.
