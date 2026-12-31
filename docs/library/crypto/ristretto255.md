# std.crypto.ristretto255

A group of a prime order made of Curve25519, RFC 9496. **It is for whoever builds a protocol** out of its rules, such as an OPRF, a login by password or a signature of several people. To sign take `ed25519`, to agree on a key `x25519`, and to encrypt to somebody [`hpke`](hpke.md).

## Numbers
A `Scalar` is a number modulo the order of the group. It is a secret unless the protocol says otherwise: it is wiped, compared in constant time, and `str` does not show it. What `reveal()` gives is a secret too.

| | |
|---|---|
| `Scalar.random(&sys.random)` | any of them |
| `Scalar.hashed(&message, &domain)` | from a message, as RFC 9497 has it |
| `Scalar.derived(&bytes)` | from 64 bytes that are random or a hash |
| `Scalar.from(&bytes)`, `reveal()` | the 32 bytes, the low one first. `None` for a number that is not below the order |
| `a + b`, `a - b`, `a * b` | |
| `a.inverse()` | 1 divided by it, `None` for 0 |

## Elements
| | |
|---|---|
| `Element.base(&scalar)` | the generator, so many times |
| `Element.hashed(&message, &domain)` | from a message, by RFC 9380. Nobody knows how many times the generator it is |
| `Element.derived(&bytes)` | the same from 64 bytes that are random or a hash |
| `Element.neutral()` | what changes nothing when it is added |
| `Element.from(&bytes)`, `bytes()` | the 32 bytes. Each element has only these, and `None` is for all others |
| `a + b`, `a - b`, `-a`, `a * scalar`, `a == b` | in constant time |

An element can be a secret, so its hash is the same for all. A table of public ones takes `bytes()` as keys.

- **`Element.from` takes the neutral element**, 32 zeros. Most protocols have to refuse it when it comes from somebody else, so compare with `Element.neutral()`.
- `domain` names the protocol, its version and what the result is for, as `"example-v1-login".bytes()`. It has 1 to 255 bytes, and any other length is a panic.

## Example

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
