# X448 and Ed448

They have the functions of [`x25519` and `ed25519`](README.md) and the same rules. `shared` gives `None` for a public key of low order, `ed448.PublicKey.from` refuses one, and signatures for the same message are always the same. Keys of X448 have 56 bytes, those of Ed448 have 57, and a signature has 114. It is the one without a context, and `Ed448ph` is not here.

They stand for 224 bits of strength, where the others have 128. **That is no reason to take them**: nobody breaks 128 bits, and a quantum computer breaks both.

## std.crypto.x448

```test
use std.encoding.base64
use std.crypto.hkdf
use std.crypto.keys
use std.crypto.sha2
use std.crypto.x448
use std.testing

test "both sides have the same key" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    (ada, bob) := (x448.PrivateKey.random(&source), x448.PrivateKey.random(&source))
    mut context := ada.public().bytes()
    context.extend!(&bob.public().bytes())
    key := (shared: &keys.Key(56)) -> keys.Key(32) {
        hkdf.of(sha2.Sha256.new, shared.reveal(), &[], &context)
    }
    key(&ada.shared(&bob.public())?) == key(&bob.shared(&ada.public())?)
}
test "kept and sent" {
    key := x448.PrivateKey.from(&List.repeat(u8(1), 56))?
    key.str() == "PrivateKey"
    x448.PrivateKey.from(key.reveal())?.public().bytes() == key.public().bytes()
    // Made by `openssl genpkey -algorithm x448`, and its public key.
    private := base64.parse("MEYCAQAwBQYDK2VvBDoEOERwLTEtEFR7UZBGPx/G0HZ5YEueGFaqRb0ocqkEkcCi8D+IlXWJaA7R6/tCfPa+yXdtCxzCCgjq")?
    public := base64.parse("MEIwBQYDK2VvAzkAOAFF6icLAkNZg03YO1Yjouwq1ddh/GoD+Ky2VhNv1THWMGig7riiRt+a49S98Ypcyj2NGYcHQSg=")?
    own := x448.PrivateKey.from_der(&private)?
    x448.PublicKey.from_der(&public)?.bytes() == own.public().bytes()
    // A key of low order.
    key.shared(&x448.PublicKey.from(&List.repeat(u8(0), 56))?) == None
}
```

## std.crypto.ed448

```test
use std.crypto.ed448
use std.testing

test "signed and checked" {
    // `sys.random` in a program.
    key := ed448.PrivateKey.random(&testing.entropy(1))
    signature := key.sign(&"pay 5".bytes())
    key.public().verifies(&"pay 5".bytes(), &signature)
    not key.public().verifies(&"pay 6".bytes(), &signature)
}
test "kept and sent" {
    key := ed448.PrivateKey.from(&List.repeat(u8(1), 57))?
    key.str() == "PrivateKey"
    ed448.PrivateKey.from(key.reveal())?.public().bytes() == key.public().bytes()
    // From a file: `pem.parse(&text)?[0].bytes`.
    mut file: List(u8) = [0x30, 71, 2, 1, 0, 0x30, 5, 6, 3, 0x2B, 0x65, 113, 4, 59, 4, 57]
    file.extend!(key.reveal())
    ed448.PrivateKey.from_der(&file)? == key
    public := ed448.PublicKey.from(&key.public().bytes())?
    signature := ed448.Signature.from(&key.sign(&[]).bytes())?
    public.verifies(&[], &signature)
    ed448.PublicKey.from(&List.repeat(u8(0), 57)) is None
}
```
