# std.crypto.argon2

```test
use std.crypto.argon2
use std.crypto.keys
use std.strings
use std.testing

// Far too cheap, so that the test is fast. Leave it out in a program.
cost := argon2.Cost(memory = 64, passes = 1, lanes = 1)

test "a password that is kept" {
    // `sys.random` in a program.
    line := argon2.stored(&"correct horse".bytes(), &testing.entropy(1), cost)
    line.starts_with("$argon2id$v=19$m=64,t=1,p=1$")
    argon2.matches(&line, &"correct horse".bytes()) == Ok(True)
    argon2.matches(&line, &"battery staple".bytes()) == Ok(False)
    small := argon2.Cost(memory = 32)
    argon2.matches(&line, &[], most = small) is Err(refusal)
        and refusal.str() == "m=64,t=1,p=1 costs more than is allowed"
}
test "a key out of a password" {
    salt := testing.entropy(1).bytes(16)
    key: keys.Key(32) = argon2.of(&"correct horse".bytes(), &salt, cost)
    key == argon2.of(&"correct horse".bytes(), &salt, cost)
}
```
