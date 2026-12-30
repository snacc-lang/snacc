# std.crypto.noise

```test
use std.crypto.noise
use std.crypto.x25519
use std.strings
use std.testing

test "a client that the server knows" {
    // `sys.random` in a program.
    (one, two) := (testing.entropy(1), testing.entropy(2))
    client := x25519.PrivateKey.random(&one)
    server := x25519.PrivateKey.random(&two)
    known := client.public()
    version := "chat 1".bytes()

    mut first := noise.Handshake.ik(client, server.public(), &one, &version)?
    mut second := noise.Handshake.answer(noise.IK, server, &two, &version)
    second.read!(&first.write!()) == Ok([])
    second.their() == Some(known)
    first.read!(&second.write!(&"welcome".bytes())) == Ok("welcome".bytes())

    mut here := first.finish!()?
    mut there := second.finish!()?
    here.hash == there.hash
    there.receiver.open!(&here.sender.seal!(&"hello".bytes())) == Ok("hello".bytes())
    here.sender.rekey!()
    there.receiver.rekey!()
    there.receiver.open!(&here.sender.seal!(&"again".bytes())) == Ok("again".bytes())
}
test "two that meet for the first time" {
    (one, two) := (testing.entropy(3), testing.entropy(4))
    mut first := noise.Handshake.xx(x25519.PrivateKey.random(&one), &one)
    mut second := noise.Handshake.answer(noise.XX, x25519.PrivateKey.random(&two), &two)
    second.read!(&first.write!()) == Ok([])
    first.read!(&second.write!()) == Ok([])
    second.read!(&first.write!()) == Ok([])
    first.finish!()?.hash == second.finish!()?.hash
}
test "a public server" {
    (one, two) := (testing.entropy(5), testing.entropy(6))
    server := x25519.PrivateKey.random(&two)
    mut first := noise.Handshake.nk(server.public(), &one, cipher = noise.Aes256)?
    mut second := noise.Handshake.answer(noise.NK, server, &two, cipher = noise.Aes256)
    mut sent := first.write!()
    sent[40] = bits.xor(sent[40], 1)
    second.read!(&sent) == Err(noise.Unauthentic)
}
```
