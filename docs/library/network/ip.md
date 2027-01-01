# std.net.ip

Parse, print and classify IP addresses. An address is bytes, 4 for IPv4 or 16 for IPv6. Nothing here connects anywhere: for that see [std.net](net.md).

```parts
use std.net.ip

// Whether a server should fetch from this address when a stranger asks it to.
public := (text: &str) -> bool {
    Ok(address) := ip.parse(text) else => return False
    not (ip.is_loopback(&address) or ip.is_private(&address) or ip.is_linklocal(&address)
        or ip.is_multicast(&address) or ip.is_unspecified(&address))
}
```

| Function | Returns |
|---|---|
| `ip.parse(&text)` | `Result(List(u8), ip.Error)` |
| `ip.print(&address)` | `str`, in the form of RFC 5952 |
| `ip.unmapped(&address)` | the address of IPv4 that `::ffff:1.2.3.4` stands for, and any other as it is |
| `ip.is_loopback`, `is_private`, `is_linklocal`, `is_multicast`, `is_unspecified` | `bool` |

`parse` refuses an IPv4 part with a leading zero, since some read it as octal. An IPv4-mapped address counts as its IPv4 address.

## Networks

`ip.Network.parse("10.0.0.0/8")` returns a `Result(ip.Network, ip.Error)`, and `ip.Network.new(&address, bits)` an `Option(ip.Network)`. The bits after the prefix are dropped. A network has `has(&address)`, `first()`, `last()`, `bits()` and `str`, and compares with `==`.

## Example

```test
use std.net.ip

test "addresses" {
    Ok(mapped) := ip.parse("::ffff:127.0.0.1") else => panic("one")
    ip.print(&mapped) == "::ffff:127.0.0.1"
    ip.print(&ip.unmapped(&mapped)) == "127.0.0.1"
    ip.is_loopback(&mapped) and not ip.is_private(&mapped)
    ip.is_private(&[10, 0, 0, 1])
    ip.is_linklocal(&[169, 254, 0, 1]) and ip.is_multicast(&[224, 0, 0, 1])
    ip.is_unspecified(&[0, 0, 0, 0])
}
test "networks" {
    Ok(net) := ip.Network.parse("192.168.1.0/24") else => panic("one")
    net.has(&[192, 168, 1, 7]) and net.last() == [192, 168, 1, 255]
    net.first() == [192, 168, 1, 0] and net.bits() == 24
    ip.Network.new(&[192, 168, 1, 9], 24) == Some(net)
}
```
