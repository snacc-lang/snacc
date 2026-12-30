# std.secret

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
