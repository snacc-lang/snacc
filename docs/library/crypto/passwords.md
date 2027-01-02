# Passwords

Store passwords with Argon2id, which makes each guess cost an attacker memory and time. The `password` is a [`Secret`](secret.md), so no text or log shows it.

| Function | Returns |
|---|---|
| `argon2.stored(&password, &sys.random)` | the line to keep, `$argon2id$v=19$m=65536,t=3,p=4$..`, with a random salt. Other programs read it too |
| `argon2.matches(&line, &password)` | `Ok(True)` when the line was made from this password |
| `argon2.of(&password, &salt)` | a key, such as `keys.Key(32)`, to encrypt a file with a password |

- `matches` returns an `argon2.Refusal`: `Unreadable` for what is no such line, `TooCostly` for one that asks for more than 1 GiB, 16 passes or 64 lanes. `most = argon2.Cost(..)` allows more or less.
- The `salt` of `of` has at least 8 bytes, better 16 random ones, and is kept beside the file. You can also add a `secret`, which is a `Secret` of its own and kept elsewhere, and `associated` bytes.

## Cost

All take an `argon2.Cost(memory = 0x1_0000, passes = 3, lanes = 4)`, `memory` in KiB. The default is what RFC 9106 asks for where memory is short: 64 MiB, about one or two tenths of a second on a 2020 laptop. More memory is better than more passes. Old lines still work after you change it, since each records its cost.

- `matches` uses as much memory and time as the line says, up to `most`. **For lines from strangers set it to what you can spare.**
- A server that checks many passwords at once needs this memory for each.
- All but the first half of the first pass reads memory at places that depend on the password, as the standard says. Someone watching the caches of the same machine learns something about it, but not from a distance.

## std.crypto.argon2

```test
use std.crypto.argon2
use std.crypto.keys
use std.secret.Secret
use std.strings
use std.testing

password := (text: &str) -> Secret(List(u8)) { Secret.from(text.bytes()) }
// Far too cheap, so that the test is fast. Leave it out in a program.
cost := argon2.Cost(memory = 64, passes = 1, lanes = 1)

test "a password that is kept" {
    // `sys.random` in a program.
    line := argon2.stored(&password("correct horse"), &testing.entropy(1), cost)
    line.starts_with("$argon2id$v=19$m=64,t=1,p=1$")
    argon2.matches(&line, &password("correct horse")) == Ok(True)
    argon2.matches(&line, &password("battery staple")) == Ok(False)
    small := argon2.Cost(memory = 32)
    argon2.matches(&line, &password(""), most = small) is Err(refusal)
        and refusal.str() == "m=64,t=1,p=1 costs more than is allowed"
}
test "a key out of a password" {
    salt := testing.entropy(1).bytes(16)
    key: keys.Key(32) = argon2.of(&password("correct horse"), &salt, cost)
    key == argon2.of(&password("correct horse"), &salt, cost)
}
```
