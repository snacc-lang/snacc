# std.quic

A tested program for [std.quic](../quic.md).

A server and a client in one program, with a certificate that signed itself:

```
use std.crypto.tls
use std.crypto.x509
use std.io
use std.net
use std.quic
use std.time

// Made for this page. Nobody else may trust it, since everybody has the key.
chain := "-----BEGIN CERTIFICATE-----\nMIIBYDCCARKgAwIBAgIUPtfjvnJMcnQpkq0crWOMguzobwwwBQYDK2VwMBIxEDAO\nBgNVBAMMB2V4YW1wbGUwIBcNMjYxMjMwMTczNDM5WhgPMjEyNjEyMDYxNzM0Mzla\nMBIxEDAOBgNVBAMMB2V4YW1wbGUwKjAFBgMrZXADIQCNp5qJ4dRWB9KS0BKypP5s\nT76Q+9w+lVo0CSYqZvtOXqN4MHYwHQYDVR0OBBYEFGQd3bHbtJrnlg2CMtYUS9Ns\nkFtiMB8GA1UdIwQYMBaAFGQd3bHbtJrnlg2CMtYUS9NskFtiMBYGA1UdEQQPMA2C\nC2V4YW1wbGUub3JnMA4GA1UdDwEB/wQEAwIHgDAMBgNVHRMBAf8EAjAAMAUGAytl\ncANBAHOLXIhyvpWv1o7ABwdeqleVqpCi3fLXhKV8L8IY/V1gL8iXi0Zbb0QWPVGd\nOjFQAsuY0h1URhxTSohbgcCYFgk=\n-----END CERTIFICATE-----\n"
key := "-----BEGIN PRIVATE KEY-----\nMC4CAQAwBQYDK2VwBCIEIPaR1oPLh60mHthlHgtaDVrqjqdxz4j4lYOoW2sPYoIL\n-----END PRIVATE KEY-----\n"

serve := (sys: &System, socket: &quic.Socket) -> Result(str) {
    identity := tls.Identity.from(&chain, &key.bytes()).expect("a certificate and its key")
    server := quic.Server(&identity, &sys.random, &sys.clock, ["echo"])
    mut arrivals := socket.arrivals()
    Some(one) := arrivals.next() else => return Ok("")
    link := server.accept(socket, one?)?
    // Until the client closes it. One stream that fails is no reason to stop.
    while link.accept() is Ok(stream) { _ = answer(&stream) }
    Ok("")
}
answer := (stream: &quic.Stream) -> Result((), quic.Error) {
    stream.write(&stream.read(100)?)?
    stream.finish()
}
ask := (sys: &System, port: int) -> Result(str) {
    roots := x509.Roots.from(&chain).expect("a certificate")
    client := quic.Client(&roots, &sys.random, &sys.clock, ["echo"])
    socket := quic.Socket.new(sys.net.udp()?)?
    link := client.connect(&socket, net.Addr("127.0.0.1", port), "example.org")?
    mut out: List(str) = []
    for word in ["one", "two", "three"] {
        // As on another network: the connection goes on from a new socket.
        if word == "two" { socket.rebind(sys.net.udp()?)? }
        stream := link.open()?
        stream.write(&word.bytes())?
        stream.finish()?
        stream.flush()?
        out.push(io.read_str(&stream.io(timeout = Some(5 * time.second)))?)
    }
    // The other side hears that this one gives up, or wants no more.
    last := link.open(both = False)?
    last.write(&"four".bytes())?
    last.reset(5)?
    back := link.open()?
    back.stop(6)?
    out.push("{last.number()} {last.is_both()} {last.write(&[1])}")
    from := link.peer_certificates()[0].names()
    quiet := link.open()?
    quiet.write(&[])?
    out.push("{io.read_all(&quiet.io(timeout = Some(time.millisecond))) is Err(why) and why.kind == io.TimedOut}")
    link.close(0, "done")
    out.push("{io.write_str(&quiet.io(), "late")}")
    link.open() is { Ok(_) => out.push("still open"), Err(why) => out.push(why.str()) }
    Ok("{out} by {link.protocol()} from {from} at {link.peer_addr().host}")
}

main := (sys: System) -> Result(()) {
    udp := sys.net.udp()?
    port := udp.port()?
    socket := quic.Socket.new(udp)?
    // Where a `preferred` address of this server would lead.
    socket.listen(sys.net.udp()?)
    sides := ["server", "client"]
    for said in sys.tasks.together(&sides, (side) {
        { side == "server" => serve(&sys, &socket), ask(&sys, port) }
    })? {
        text := said?
        if text != "" { sys.stdout.print(text) }
    }
    Ok(())
}
```
```output
["one", "two", "three", "2 False Err(the stream is over)", "True", "Err(the connection was closed, code 0: done: connection closed)", "the connection was closed, code 0: done"] by echo from ["example.org"] at 127.0.0.1
```
