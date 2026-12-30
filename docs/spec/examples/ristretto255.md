# std.crypto.ristretto255

```test
use std.crypto.ristretto255
use std.strings
use std.testing

test "a server helps with a password and does not see it" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    domain := "example-v1-login".bytes()
    key := ristretto255.Scalar.random(&source)

    // The other side hides the password behind a number that it uses once.
    password := ristretto255.Element.hashed(&"hunter2".bytes(), &domain)
    blind := ristretto255.Scalar.random(&source)
    sent := (password * blind).bytes()

    // The server knows neither.
    got := ristretto255.Element.from(&sent)?
    got != ristretto255.Element.neutral()
    answer := got * key

    answer * blind.inverse()? == password * key
}
test "numbers and elements" {
    source := testing.entropy(1)
    a := ristretto255.Scalar.random(&source)
    b := ristretto255.Scalar.hashed(&"b".bytes(), &"example-v1-number".bytes())
    one := ristretto255.Element.base(&a)
    two := ristretto255.Element.base(&b)
    one + two == ristretto255.Element.base(&(a + b))
    one - two == ristretto255.Element.base(&(a - b)) and one + -one == ristretto255.Element.neutral()
    one * b == ristretto255.Element.base(&(a * b))
    ristretto255.Scalar.from(&a.reveal())? == a and a.str() == "Scalar"
    bytes := List.repeat(u8(7), 64)
    ristretto255.Scalar.derived(&bytes)? != a
    ristretto255.Element.derived(&bytes)? != one
}
```
