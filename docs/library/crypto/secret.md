# std.secret

Put a password, token or key in a `Secret(T)` to keep it out of logs, messages and conditions, and to wipe it when dropped.

```
use std.secret.Secret
use std.strings

token := Secret.from("4f1c-9a20".bytes())
shown := "{token}"
```

`shown` is `Secret`, also in a log and in a panic message. You cannot use the value in an `if`, as an index or with `<`, and it does not become JSON.

| Function | Does |
|---|---|
| `Secret.from(value)` | takes the value |
| `secret.reveal()` | lends the value. **It is the only way out**, so one search finds every use |
| `one == other` | compares integers, `bool`, and lists and arrays of those in constant time. Only the length shows |

## Wiping

- **It is wiped when dropped**, with everything in it: numbers, lists, arrays, records and variants. So it cannot be copied.
- A `str` cannot be wiped, since others can share it. Keep `text.bytes()` instead.
- Earlier copies are not wiped: the text the bytes came from, the old memory of a list that grew, registers and the stack.
- A type with private fields and its own `drop!`, such as a `Key`, a `Secret` or a file, takes care of itself and is left alone. One with private fields and no `drop!` cannot go in.
- A type with public fields and a `drop!` cannot go in either, since its `drop!` would see the zeros.

## Numbers

You can compute with secret integers:

| Function | Returns |
|---|---|
| `a +% b`, `a -% b`, `a *% b` | another `Secret`. They wrap around, since a panic would reveal something |
| `a.and(&b)`, `a.or(&b)`, `a.xor(&b)`, `a.not()` | the same, bit by bit |
| `a.shl(n)`, `a.shr(n)` | the same, `n` places further. `n` is no secret |
| `a.equal(&b)`, `a.less(&b)` | a [`Choice`](constant.md), which no `if` takes either |
| `a.chosen(&when, &b)` | `a` when it holds, else `b`, without a branch |

## Example

```test
use std.secret.Secret
use std.strings

token := (text: &str) -> Secret(List(u8)) { Secret.from(text.bytes()) }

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
    (a, b) := (Secret.from(u32(7)), Secret.from(u32(12)))
    (a +% b).xor(&a).reveal() == 20
    (a -% b).reveal() == 0xFFFF_FFFB
    (a *% b).and(&b).or(&a).reveal() == 7
    a.not().shr(28).shl(1).reveal() == 30
    a.less(&b).reveal() and not a.equal(&b).reveal()
    a.chosen(&a.less(&b), &b).reveal() == 7
}
```
