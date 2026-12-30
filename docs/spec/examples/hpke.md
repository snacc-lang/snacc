# std.crypto.hpke

```test
use std.crypto.hpke
use std.crypto.keys
use std.crypto.x25519
use std.crypto.xwing
use std.strings
use std.testing

test "one message" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := xwing.DecapsulationKey.random(&source)
    context := "backup of 2026".bytes()
    sealed := hpke.seal(&key.public(), &"hello".bytes(), &context, &source)?
    hpke.open(&key, &sealed, &context) == Ok("hello".bytes())
    hpke.open(&key, &sealed, &"another use".bytes()) == Err(hpke.Unauthentic)
}
test "many messages" {
    source := testing.entropy(2)
    key := x25519.PrivateKey.random(&source)
    context := "chat".bytes()
    mut sender := hpke.Sender.new(&key.public(), &context, &source, hpke.Aes128)?
    mut receiver := hpke.Receiver.new(&key, &sender.sent(), &context, hpke.Aes128)?
    (one, two) := (sender.seal!(&"1".bytes()), sender.seal!(&"2".bytes()))
    receiver.open!(&two) == Err(hpke.Unauthentic)
    receiver.open!(&one) == Ok("1".bytes())
    receiver.open!(&two) == Ok("2".bytes())
    // A key for the answer.
    mine: keys.Key(32) = sender.export(&"answer".bytes())
    mine == receiver.export(&"answer".bytes())
}
```
