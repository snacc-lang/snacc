# Addresses and networks

`std.net.ip` works on addresses as bytes, four of IPv4 or sixteen of IPv6. It reaches nothing: connections are in [system](system.md).

```parts
use std.net.ip

// Whether a server should fetch from this address when a stranger asks it to.
public := (text: &str) -> bool {
    Some(address) := ip.parse(text) else => return False
    not (ip.is_loopback(&address) or ip.is_private(&address) or ip.is_linklocal(&address)
        or ip.is_multicast(&address) or ip.is_unspecified(&address))
}
```

| Function | Gives |
|---|---|
| `ip.parse(&text)` | `Option(List(u8))`. A part of IPv4 with a zero in front is refused, since some read it as base 8 |
| `ip.print(&address)` | `str` as RFC 5952 has it |
| `ip.is_loopback`, `is_private`, `is_linklocal`, `is_multicast`, `is_unspecified` | `bool`. A mapped address of IPv4 counts as that one |

## Networks
`ip.Network.parse("10.0.0.0/8")` and `ip.Network.new(&address, bits)` give an `Option(ip.Network)`. The bits behind the length are dropped. It has `has(&address)`, `first()`, `last()`, `bits()` and `str`, and compares with `==`.
