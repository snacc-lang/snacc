# std.net

A server and a client in one program:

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
    server.write(&"bye".bytes())?
    sys.stdout.print("{str.from(&client.read(100)?)}")
    sys.stdout.print("{sys.net.resolve("127.0.0.1")?}")
    Ok(())
}
```
```output
True
hello from 127.0.0.1
bye
["127.0.0.1"]
```

```test
use std.net

test "an address" {
    net.Addr("127.0.0.1", 80).str() == "127.0.0.1:80"
    net.Addr("::1", 80).str() == "[::1]:80"
}
```
