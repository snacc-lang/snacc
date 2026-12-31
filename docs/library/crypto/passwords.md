# Passwords

Who steals a list of passwords tries billions of guesses. With Argon2id each of them costs memory and time.

- `password` is a [`Secret`](secret.md), so no text or log shows it.
- `argon2.stored(&password, &sys.random)` gives the line to keep, `$argon2id$v=19$m=65536,t=3,p=4$..`, with a random salt in it. Other programs read it too.
- `argon2.matches(&line, &password)` is `Ok(True)` when the line was made from this password. The error is an `argon2.Refusal`: `Unreadable` for what is no such line, and `TooCostly` for one that asks for more than 1 GiB, 16 passes or 64 lanes. Another `most = argon2.Cost(..)` allows more, or less.
- `key: keys.Key(32) = argon2.of(&password, &salt)` makes a key, to encrypt a file with a password. `salt` has at least 8 bytes, better 16 random ones, and is kept beside the file. A `secret` that is kept elsewhere and `associated` bytes can go in as well.

All take an `argon2.Cost(memory = 0x1_0000, passes = 3, lanes = 4)`, `memory` in KiB. The default is what RFC 9106 asks for where memory is short: 64 MiB, and on a laptop of 2020 about a tenth of a second or two. More memory is better than more passes. Whoever changes it can still read old lines, since each says what it cost.

- `matches` takes as much memory and time as the line says, up to `most`. For lines that come from strangers set it to what you can spare.
- A server that checks many passwords at once needs the memory for each of them.
- All but the first half of the first pass reads places that depend on the password, as the standard has it. Someone who watches the caches of the same computer learns something of the password, but not from a distance.

## std.crypto.argon2

```test
use std.crypto.argon2
use std.crypto.keys
use std.secret.Secret
use std.strings
use std.testing

password := (text: &str) -> Secret(List(u8)) { Secret.of(text.bytes()) }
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
