# std.net.ip

```test
use std.net.ip

test "addresses" {
    Some(mapped) := ip.parse("::ffff:127.0.0.1") else => panic("one")
    ip.print(&mapped) == "127.0.0.1"
    ip.is_loopback(&mapped) and not ip.is_private(&mapped)
    ip.is_private(&[10, 0, 0, 1])
    ip.is_linklocal(&[169, 254, 0, 1]) and ip.is_multicast(&[224, 0, 0, 1])
    ip.is_unspecified(&[0, 0, 0, 0])
}
test "networks" {
    Some(net) := ip.Network.parse("192.168.1.0/24") else => panic("one")
    net.has(&[192, 168, 1, 7]) and net.last() == [192, 168, 1, 255]
    net.first() == [192, 168, 1, 0] and net.bits() == 24
    ip.Network.new(&[192, 168, 1, 9], 24) == Some(net)
}
```
