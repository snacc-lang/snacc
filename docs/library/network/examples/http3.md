# HTTP/3, a server and its client

A tested server and client in one program for [HTTP/3](../http3.md), with a certificate that signed itself:

```
use std.crypto.tls
use std.crypto.x509
use std.http
use std.io
use std.quic
use std.sort

// Made for this page. Nobody else may trust it, since everybody has the key.
chain :=
    "-----BEGIN CERTIFICATE-----\nMIIBXDCCAQ6gAwIBAgIUDrmbtQCetC8JKgj9knXe/XUtNAcwBQYDK2VwMBIxEDAO\nBgNVBAMMB2V4YW1wbGUwIBcNMjYxMjMwMTk1MjI4WhgPMjEyNjEyMDYxOTUyMjha\nMBIxEDAOBgNVBAMMB2V4YW1wbGUwKjAFBgMrZXADIQCrNMgpjHvidZZNdVi3wAsY\nZWs+e7F58aEG4LqF6zmum6N0MHIwHQYDVR0OBBYEFEYDBIS5+3KO6yS7Rn00OpnN\n6DxYMB8GA1UdIwQYMBaAFEYDBIS5+3KO6yS7Rn00OpnN6DxYMA8GA1UdEwEB/wQF\nMAMBAf8wDwYDVR0RBAgwBocEfwAAATAOBgNVHQ8BAf8EBAMCB4AwBQYDK2VwA0EA\nQUEMpOoSF7upuX4ty2iToGsChsp8MlRr0Z4BprgZsKR526kaqo6et6uLX59rqLdr\niKICAOMyOXuC4o0uH4vkCw==\n-----END CERTIFICATE-----\n"
key :=
    "-----BEGIN PRIVATE KEY-----\nMC4CAQAwBQYDK2VwBCIEILBIX+HEZKrWSGGYW9V9cQFgirl+q+02Dh++TKyimm83\n-----END PRIVATE KEY-----\n"
// Lets one in, so that the program ends.
Door := (of: quic.Arrivals, open: bool) {
    next := (&mut self) -> Option(Result(quic.Arrival, io.Error)) {
        not self.open => None
        self.open = False
        self.of.next()
    }
}
serve := (sys: &System, socket: &quic.Socket) -> Result(str) {
    identity := tls.Identity.from(&chain, &key.bytes()).expect("a certificate and its key")
    secure := quic.Server(&identity, &sys.random, &sys.clock, ["h3"])
    server := http.Server(&sys.tasks, &sys.clock)
    server.run_quic(Door(socket.arrivals(), True), socket, &secure, (request) {
        http.Response.plain("{request.method} {request.url.path()}")
    })?
    Ok("the server is done")
}
ask := (sys: &System, port: int) -> Result(str) {
    roots := x509.Roots.from(&chain).expect("a certificate")
    socket := quic.Socket.new(sys.net.udp()?)?
    plain := http.Client.new(&sys.net, &roots, &sys.random, &sys.clock)
    // This server says nothing over TCP.
    client := plain.quic(&socket, always = True)
    answer := client.get("https://127.0.0.1:{port}/a")?
    Ok("{answer.status} {str.from(&answer.body(1000)?)}")
}
main := (sys: System) -> Result(()) {
    udp := sys.net.udp()?
    port := udp.port()?
    socket := quic.Socket.new(udp)?
    mut all: List(str) = []
    for said in sys.tasks.together(&[True, False], (side) {
        { side => serve(&sys, &socket), ask(&sys, port) }
    })? { all.push(said?) }
    // Either can be done first.
    for said in all.sorted() { sys.stdout.print(said) }
    Ok(())
}
```
```output
200 GET /a
the server is done
```
