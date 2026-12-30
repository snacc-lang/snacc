# std.crypto.mldsa

```test
use std.crypto.mldsa
use std.testing

test "signed and checked" {
    // `sys.random` in a program.
    source := testing.entropy(1)
    key := mldsa.PrivateKey65.random(&source)
    message := "pay 5".bytes()
    signature := key.sign(&message, &source)
    key.public().verifies(&message, &signature)
    not key.public().verifies(&"pay 6".bytes(), &signature)
    // Only for this use of the key.
    purpose := "invoices".bytes()
    other := key.sign_deterministic(&message, context = &purpose)
    key.public().verifies(&message, &other, context = &purpose)
    not key.public().verifies(&message, &other)
}
test "kept and sent" {
    key := mldsa.PrivateKey44.from(&List.repeat(u8(1), 32))?
    key.str() == "PrivateKey"
    key == mldsa.PrivateKey44.from(key.reveal())?
    // From a file: `pem.parse(&text)?[0].bytes`.
    mut file: List(u8) = [0x30, 52, 2, 1, 0, 0x30, 11, 6, 9, 0x60, 0x86, 0x48, 1, 0x65, 3, 4, 3, 17]
    file.extend!(&[4, 34, 0x80, 32])
    file.extend!(key.reveal())
    mldsa.PrivateKey44.from_der(&file)? == key
    public := mldsa.PublicKey44.from(&key.public().bytes())?
    signature := mldsa.Signature44.from(&key.sign_deterministic(&[]).bytes())?
    public.verifies(&[], &signature)
    mldsa.PublicKey44.from(&[1, 2]) is None
}
```
