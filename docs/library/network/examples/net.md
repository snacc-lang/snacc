# std.net

Tested programs for [std.net](../net.md) and [datagrams and Unix sockets](../sockets.md). First, a server and a client in one program:

```
use std.io
use std.time

main := (sys: System) -> Result((), io.Error) {
    listener := sys.net.listen(0)?
    listener.set_timeout(Some(5 * time.second))?
    client := sys.net.host("127.0.0.1", listener.port()?).connect(timeout = 5 * time.second)?
    server := listener.accept()?
    server.set_timeout(read = Some(5 * time.second))?
    sys.stdout.print("{server.timeouts()? == (Some(5 * time.second), None)}")
    client.write(&"hello".bytes())?
    // Nothing more comes, so the other end reads until here.
    client.shutdown()?
    sys.stdout.print("{io.read_str(&server)?} from {server.peer_addr()?.host}")
    sys.stdout.print("{server.own_addr()? == client.peer_addr()?}")
    // How much of it went in a second, and whether the client has something within five.
    sent := server.write_within(&"bye".bytes(), time.second)?
    sys.stdout.print("{sent} {client.ready(5 * time.second)?}")
    sys.stdout.print("{str.from(&client.read(100)?)}")
    sys.stdout.print("{sys.net.resolve("127.0.0.1")?}")
    Ok(())
}
```
```output
True
hello from 127.0.0.1
True
3 True
bye
["127.0.0.1"]
```

A part of the network, and what is outside of it:

```
use std.io

main := (sys: System) -> Result(()) {
    listener := sys.net.listen(0)?
    port := listener.port()?
    mine := sys.net.only(&["localhost:{port}"])?
    sys.stdout.print("{mine.host("localhost", port).connect() is Ok(_)}")
    for (host, other) in [("127.0.0.2", port), ("localhost", port + 1), ("example.org", 443)] {
        sys.stdout.print("{mine.host(host, other).connect() is Err(why) and why.kind == io.Outside}")
    }
    // For an address that a stranger gave, whatever it leads to.
    world := sys.net.public()
    sys.stdout.print("{world.host("localhost", port).connect() is Err(why) and why.kind == io.Outside}")
    Ok(())
}
```
```output
True
True
True
True
True
```

A listener that is closed:

```
use std.io
use std.time

main := (sys: System) -> Result((), io.Error) {
    listener := sys.net.listen(0)?
    client := sys.net.host("127.0.0.1", listener.port()?).connect(timeout = 5 * time.second)?
    client.write(&"one".bytes())?
    for stream in listener.incoming() {
        sys.stdout.print("{str.from(&stream?.read(10)?)}")
        listener.close()
    }
    sys.stdout.print("{listener.accept() is Err(_)}")
    Ok(())
}
```
```output
one
True
```

```test
use std.net

test "an address" {
    net.Addr("127.0.0.1", 80).str() == "127.0.0.1:80"
    net.Addr("::1", 80).str() == "[::1]:80"
}
```

Datagrams, with anybody and with one:

```
use std.io
use std.net
use std.time

main := (sys: System) -> Result((), io.Error) {
    server := sys.net.udp()?
    server.set_timeout(read = Some(5 * time.second))?
    client := sys.net.host("127.0.0.1", server.port()?).datagrams()?
    client.set_timeout(read = Some(5 * time.second))?
    client.send(&"ping".bytes())?
    got: net.Datagram = server.receive()?
    sys.stdout.print("{str.from(&got.bytes)} from {got.from.host}")
    server.send(&"pong".bytes(), &got.from)?
    sys.stdout.print("{str.from(&client.receive()?)}")
    Ok(())
}
```
```output
ping from 127.0.0.1
pong
```

Two programs of one machine. Datagrams at a path are not on Windows:

```
use std.io
use std.time

main := (sys: System) -> Result((), io.Error) {
    dir := sys.fs.temp_dir(".")?
    unix := dir.dir().socket("talk")?
    listener := unix.listen()?
    client := unix.connect(timeout = 5 * time.second)?
    server := listener.accept()?
    io.write_str(&client, "hello")?
    client.shutdown()?
    sys.stdout.print("{io.read_str(&server)?}")

    notes := dir.dir().socket("notes")?
    notes.bind() is {
        Err(why) => sys.stdout.print("{why.kind == io.Unsupported}")
        Ok(inbox) => {
            inbox.set_timeout(Some(5 * time.second))?
            notes.datagrams()?.send(&"ready".bytes())?
            sys.stdout.print("{inbox.receive()? == "ready".bytes()}")
        }
    }
    Ok(())
}
```
```output
hello
True
```
