# std.crypto.ristretto255

A group of prime order made from Curve25519 (RFC 9496). **Use it only to build a protocol**, such as an OPRF, a password login or a multi-party signature. To sign take `ed25519`, to agree on a key `x25519`, and to encrypt to somebody [`hpke`](hpke.md).

## Numbers

A `Scalar` is a number modulo the group order. It is secret unless the protocol says otherwise: it is wiped, compared in constant time, and `str` hides it. What `reveal()` returns is secret too.

| Function | Returns |
|---|---|
| `Scalar.random(&sys.random)` | a random scalar |
| `Scalar.hashed(&message, &domain)` | one from a message, as in RFC 9497 |
| `Scalar.derived(&bytes)` | one from 64 bytes that are random or a hash |
| `Scalar.from(&bytes)`, `reveal()` | to and from 32 little-endian bytes. `None` for a number not below the order |
| `a + b`, `a - b`, `a * b` | arithmetic |
| `a.inverse()` | 1 divided by it, `None` for 0 |

## Elements

| Function | Returns |
|---|---|
| `Element.base(&scalar)` | the generator times the scalar |
| `Element.hashed(&message, &domain)` | an element from a message (RFC 9380), with no known discrete logarithm |
| `Element.derived(&bytes)` | the same from 64 bytes that are random or a hash |
| `Element.neutral()` | the neutral element |
| `Element.from(&bytes)`, `bytes()` | to and from the 32 bytes. Each element has one encoding, others are `None` |
| `a + b`, `a - b`, `-a`, `a * scalar`, `a == b` | in constant time |

- An element can be secret, so all elements hash the same. Use `bytes()` as keys in a table of public ones.
- **`Element.from` accepts the neutral element**, 32 zeros. Most protocols have to refuse it from others, so compare with `Element.neutral()`.
- `domain` names the protocol, version and purpose, as in `"example-v1-login".bytes()`. It has 1 to 255 bytes, other lengths panic.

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
