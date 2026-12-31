# std.secret

A `Secret(T)` keeps a password, a token or a key out of the places where it does not belong. It is an ordinary type of `std.secret`.

```
use std.secret.Secret
use std.strings

token := Secret.of("4f1c-9a20".bytes())
shown := "{token}"
```

`shown` is `Secret`, in a log and in the text of a panic too. No `if` takes the value, no index and no `<`, and it does not become JSON.

| Function | Does |
|---|---|
| `Secret.of(value)` | takes the value itself |
| `secret.reveal()` | lends the value. **It is the only way out**, so one search finds each of them |
| `one == other` | compares in constant time: integers, `bool`, and lists and arrays of those. Only the length shows |

- **It is wiped when nobody has it any more**, with all that stands in it: numbers, lists, arrays, records and variants. So it cannot be copied.
- A `str` cannot be wiped, since others can have the same one. Keep `text.bytes()`.
- What was there before is not wiped: the text that the bytes came from, the old memory of a list that grew, registers and the stack.
- A type with private fields and a `drop!` of its own looks after itself, as a `Key`, another `Secret` or a file does: it is left alone. One without a `drop!` does not fit in.
- A type with public fields and a `drop!` does not fit in either, since its `drop!` would see the zeros.

## Numbers
Integers can be worked with while they are secret:

| Function | Gives |
|---|---|
| `a +% b`, `a -% b`, `a *% b` | another `Secret`. They wrap around, since a panic would show something |
| `a.and(&b)`, `a.or(&b)`, `a.xor(&b)`, `a.not()` | the same, bit by bit |
| `a.shl(n)`, `a.shr(n)` | the same, `n` places further. `n` is no secret |
| `a.equals(&b)`, `a.less(&b)` | a [`Choice`](constant.md), which no `if` takes either |
| `a.chosen(&when, &b)` | `a` when it holds, else `b`, without a branch |

## Example

```test
use std.secret.Secret
use std.strings

token := (text: &str) -> Secret(List(u8)) { Secret.of(text.bytes()) }

test "a token that nothing shows" {
    given := token("4f1c-9a20")
    given == token("4f1c-9a20") and given != token("4f1c-9a21")
    "{given}" == "Secret" and given.str() == "Secret"
    given.reveal().len() == 9
}
Login := (user: str, given: Secret(List(u8)))
test "in a record" {
    "{Login("ada", token("hunter2"))}" == "Login(user = \"ada\", given = Secret)"
}
test "numbers without a branch" {
    (a, b) := (Secret.of(u32(7)), Secret.of(u32(12)))
    (a +% b).xor(&a).reveal() == 20
    (a -% b).reveal() == 0xFFFF_FFFB
    (a *% b).and(&b).or(&a).reveal() == 7
    a.not().shr(28).shl(1).reveal() == 30
    a.less(&b).reveal() and not a.equals(&b).reveal()
    a.chosen(&a.less(&b), &b).reveal() == 7
}
```
