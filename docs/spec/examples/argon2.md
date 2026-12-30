# std.crypto.argon2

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
