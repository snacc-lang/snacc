# std.crypto.tls

Tested programs for [std.crypto.tls](../tls.md).

A server and a client in one program, with a certificate that signed itself:

```
use std.crypto.tls
use std.crypto.x509
use std.io
use std.net
use std.time

// Made for this page. Nobody else may trust it, since everybody has the key.
chain := "-----BEGIN CERTIFICATE-----\nMIIBYDCCARKgAwIBAgIUPtfjvnJMcnQpkq0crWOMguzobwwwBQYDK2VwMBIxEDAO\nBgNVBAMMB2V4YW1wbGUwIBcNMjYxMjMwMTczNDM5WhgPMjEyNjEyMDYxNzM0Mzla\nMBIxEDAOBgNVBAMMB2V4YW1wbGUwKjAFBgMrZXADIQCNp5qJ4dRWB9KS0BKypP5s\nT76Q+9w+lVo0CSYqZvtOXqN4MHYwHQYDVR0OBBYEFGQd3bHbtJrnlg2CMtYUS9Ns\nkFtiMB8GA1UdIwQYMBaAFGQd3bHbtJrnlg2CMtYUS9NskFtiMBYGA1UdEQQPMA2C\nC2V4YW1wbGUub3JnMA4GA1UdDwEB/wQEAwIHgDAMBgNVHRMBAf8EAjAAMAUGAytl\ncANBAHOLXIhyvpWv1o7ABwdeqleVqpCi3fLXhKV8L8IY/V1gL8iXi0Zbb0QWPVGd\nOjFQAsuY0h1URhxTSohbgcCYFgk=\n-----END CERTIFICATE-----\n"
key := "-----BEGIN PRIVATE KEY-----\nMC4CAQAwBQYDK2VwBCIEIPaR1oPLh60mHthlHgtaDVrqjqdxz4j4lYOoW2sPYoIL\n-----END PRIVATE KEY-----\n"

serve := (sys: &System, listener: &net.Listener) -> Result(str) {
    identity := tls.Identity.from(&chain, &key.bytes()).expect("a certificate and its key")
    server := tls.Server(&identity, &sys.random, &sys.clock, protocols = ["echo"])
    stream := server.accept(listener.accept()?)?
    stream.write(&io.read_all(&stream)?)?
    stream.shutdown()?
    Ok("")
}
ask := (sys: &System, port: int) -> Result(str) {
    roots := x509.Roots.from(&chain).expect("a certificate")
    client := tls.Client(&roots, &sys.random, &sys.clock, protocols = ["echo"])
    stream := client.connect(sys.net.host("127.0.0.1", port).connect()?, "example.org")?
    stream.set_timeout(read = Some(5 * time.second))?
    stream.write(&"hello".bytes())?
    stream.shutdown()?
    Ok("{stream.ready(5 * time.second)?} {io.read_str(&stream)?} by {stream.protocol()} from {stream.peer_certificates()[0].names()}")
}

main := (sys: System) -> Result(()) {
    listener := sys.net.listen(0)?
    port := listener.port()?
    sides := ["server", "client"]
    for said in sys.tasks.together(&sides, (side) {
        { side == "server" => serve(&sys, &listener), ask(&sys, port) }
    })? {
        text := said?
        if text != "" { sys.stdout.print("{text}") }
    }
    Ok(())
}
```
```output
True hello by Some("echo") from ["example.org"]
```

```test
use std.crypto.tls

test "an identity needs both" {
    tls.Identity.from("no certificate", &"no key".bytes()) == Err(tls.Mismatch.Chain)
    tls.Alert.from(40).str() == "the two sides have nothing in common"
}
```
