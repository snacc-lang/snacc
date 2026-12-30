# std.crypto.slhdsa

```test
use std.crypto.slhdsa
use std.testing

test "signed, checked and kept" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    kind := slhdsa.Kind.Sha128f
    key := slhdsa.PrivateKey.random(kind, &source)
    key.str() == "PrivateKey"
    message := "version 2".bytes()
    purpose := "updates".bytes()
    signature := key.sign(&message, &source, context = &purpose)
    signature.bytes().len() == 17_088
    // The other side has the bytes, and knows the kind.
    public := slhdsa.PublicKey.from(kind, &key.public().bytes())?
    given := slhdsa.Signature.from(kind, &signature.bytes())?
    public.verifies(&message, &given, context = &purpose)
    not public.verifies(&message, &given)
    key == slhdsa.PrivateKey.from(kind, key.reveal())?
}
test "the same signature each time" {
    key := slhdsa.PrivateKey.random(slhdsa.Kind.Sha128f, &testing.entropy(2))
    key.sign_deterministic(&[1]).bytes() == key.sign_deterministic(&[1]).bytes()
}
```
