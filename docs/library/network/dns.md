# std.net.dns

Asks DNS for any record of a name: addresses, mail servers, texts, services and the rest. To connect to a host you do not need it: [`sys.net.host`](net.md#connecting) looks the address up on its own.

```parts
use std.lists
use std.net.dns

// Where mail for a domain goes, or why nobody knows.
servers := (names: &dns.Resolver, domain: &str) -> Result(List(str), dns.Error) {
    names.mx(domain) is {
        Ok(answer) => Ok(answer.records.map((one) { one.host.copy() }))
        // Then the domain itself takes it, RFC 5321.
        Err(why) and why.kind == dns.NoRecord => Ok([domain.copy()])
        Err(why) => Err(why)
    }
}
```

`dns.resolver(&sys.net)` makes the `Resolver`. It is the right to look names up and no other, so pass it to code that should not connect anywhere. **Whoever has it can still tell others something**, by the names that it asks for.

## Questions

| Call | `records` of the answer |
|---|---|
| `names.a(&name)`, `.aaaa(&name)` | `List(str)`, IPv4 or IPv6 addresses |
| `.txt(&name)` | `List(Txt)`. `"{one}"` is the whole text, `one.parts` are the pieces of it |
| `.mx(&name)` | `List(Mx)` with `preference` and `host`, in the order to try them |
| `.srv(&name)` | `List(Srv)` with `priority`, `weight`, `port` and `host`, in the order to try them |
| `.cname(&name)`, `.ns(&name)` | `List(str)`, what the name is an alias for; the servers of a zone |
| `.ptr(&dns.reverse(&address)?)` | `List(str)`, the names of an address |
| `.caa(&name)` | `List(Caa)` with `is_critical`, `tag` and `value`. Only this name is asked, and not those above it |
| `.tlsa(&name)` | `List(Tlsa)` with `usage`, `selector`, `matching` and `data` |
| `.ask(&name, kind)` | `List(List(u8))`, the bytes of any other kind by its number |

- Each returns a `Result(Answer(T), dns.Error)`. An `Answer` has at least one record.
- `answer.name` is whose records these are: aliases are followed, except by `cname`.
- `answer.ttl` is how long they hold, in nanoseconds. Nothing is kept: each call asks again.
- `answer.is_checked` is what the server says about the signatures of DNSSEC. **It is worth as much as the way to that server**: trust it from one on this machine, and not from that of a café. Without it `tlsa` proves nothing.
- A `host` of `.` in `Mx` or `Srv` says that there is no such service.
- Kinds as old as SOA can shorten names in a way that the bytes of `ask` alone do not explain.

## Names

A name is always complete, with or without a dot at the end. Nothing is put behind it, and `/etc/hosts` does not count. International names need their ASCII form, `xn--..`. In a name that comes back, everything but letters, digits, `-` and `_` is written as `\046`, and can be asked for like that.

What a record says comes from whoever owns the name. Treat it like any input.

## Errors

`why.kind` is a `dns.Kind`, and `"{why}"` has the name in front:

| Kind | Means |
|---|---|
| `NoName` | nobody has this name |
| `NoRecord` | the name exists, and has no record of this kind |
| `BadName` | it can be no name, and nobody was asked |
| `Failed(code)` | all servers failed, the last one with this code: 2 for a failure, which wrong signatures are too, and 5 for a refusal |
| `TimedOut` | no server answered |
| `Corrupt` | the answer is broken, or its aliases go in a circle |
| `NoServer` | the system names no server |
| `System(kind)` | the [`io.Kind`](../system/io.md) of the system, such as `Unreachable` |

Only `NoName` and `NoRecord` say something about the name. After any other, you know nothing.

## Servers

`dns.resolver(&sys.net, servers = None, timeout = 10 * time.second)` returns a `Result(Resolver, io.Error)`. `servers` can be `Some([net.Addr("192.0.2.1", 53)])`, with addresses and no names. Without them it takes those of the system, as they are at each question:

- Linux: `/etc/resolv.conf`, and this machine when it names none
- macOS: the same file, which has the servers of the main network only, and not those of a VPN for some names
- Windows: those of all networks that are up and have a gateway
- WASI: `io.Unsupported`

The servers are asked one after the other. One that is silent gets 2 seconds, and is asked up to twice more with 4 and 8. `timeout` is for all of it. A question goes over UDP, from a random port with a random number, and again over TCP when the answer does not fit.

Questions are not encrypted: others on the way can read them, and change what comes back.

## Example

A server and every question to it, in one program, is in [examples/dns.md](examples/dns.md).
