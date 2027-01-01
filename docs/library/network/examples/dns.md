# std.net.dns

A tested program for [std.net.dns](../dns.md). Its server knows one record of each kind, whatever the name is:

```
use std.encoding.binary
use std.lists
use std.net
use std.net.dns
use std.strings
use std.time

// `mx.test`, as it stands in a message.
host := "\x02mx\x04test\x00"
// The data of one record by its kind.
held := (kind: int) -> Option(List(u8)) {
    kind is {
        1 => Some([192, 0, 2, 7])
        28 => Some([0x20, 1, 0xD, 0xB8].concat(&List.repeat(u8(0), 11)).concat(&[7]))
        2 | 5 | 12 => Some(host.bytes())
        15 => Some([0, 10].concat(&host.bytes()))
        // Two pieces of one text.
        16 => Some("\x07v=spf1 \x04-all".bytes())
        // Priority 1, weight 2, port 993.
        33 => Some([0, 1, 0, 2, 3, 0xE1].concat(&host.bytes()))
        52 => Some([3, 1, 1, 0xAB, 0xCD])
        99 => Some([1, 2, 3])
        257 => Some("\x00\x05issueca.test".bytes())
        _ => None
    }
}
serve := (udp: &net.Udp) -> Result(()) {
    while {
        asked := udp.receive()?
        asked.bytes.len() == 0 => return Ok(())
        mut end := 12
        while asked.bytes[end] != 0 { end += 1 }
        kind: u16 = binary.read(&asked.bytes, end + 1, binary.Big)
        mut out := asked.bytes.slice(0, end + 5)
        found := held(int(kind))
        // An answer with a record or none, and nothing else.
        out[2] = 0x81
        out[3] = 0x80
        out[7] = { found is Some(_) => 1, 0 }
        out[11] = 0
        if found is Some(data) {
            // For the name at byte 12, and for 60 seconds.
            out.extend!(&[192, 12])
            binary.push(&mut out, kind, binary.Big)
            out.extend!(&[0, 1, 0, 0, 0, 60, 0, u8(data.len())])
            out.extend!(&data)
        }
        udp.send(&out, &asked.from)?
    }
}
ask := (names: &dns.Resolver) -> Result(List(str), dns.Error) {
    name := "example.test"
    text := names.txt(name)?
    mail := names.mx(name)?
    imap := names.srv("_imaps._tcp.example.test")?
    Ok([
        "{names.a(name)?.records} {names.aaaa(name)?.records}"
        "{text.name}: {text.records} for {text.ttl / time.second} s, checked: {text.is_checked}"
        text.records[0].str()
        "{mail.records[0].host} {imap.records[0].host}:{imap.records[0].port}"
        "{names.cname(name)?.records} {names.ns(name)?.records}"
        "{names.ptr(&dns.reverse("192.0.2.7").expect("an address"))?.records}"
        "{names.caa(name)?.records[0]}"
        "{names.tlsa("_25._tcp.mx.test")?.records[0].data}"
        "{names.ask(name, 99)?.records}"
        { names.ask(name, 100) is { Ok(_) => "", Err(why) => why.str() } }
        { names.a("a..b") is { Ok(_) => "", Err(why) => why.kind.str() } }
    ])
}
main := (sys: System) -> Result {
    udp := sys.net.udp()?
    here := net.Addr("127.0.0.1", udp.port()?)
    // `dns.resolver(&sys.net)?` asks the servers of the system.
    names := dns.resolver(&sys.net, servers = Some([here.copy()]))?
    for said in sys.tasks.over(&[True, False], 2, (serves) -> Result(List(str)) {
        serves => { serve(&udp)?, Ok([]) }
        out := ask(&names)
        sys.net.udp()?.send(&[], &here)?
        Ok(out?)
    }) { for line in &said? { sys.stdout.print("{line}") } }
    Ok(())
}
```
```output
["192.0.2.7"] ["2001:db8::7"]
example.test: [v=spf1 -all] for 60 s, checked: False
v=spf1 -all
mx.test mx.test:993
["mx.test"] ["mx.test"]
["mx.test"]
Caa(is_critical = False, tag = "issue", value = "ca.test")
[171, 205]
[[1, 2, 3]]
example.test: no such record
not a valid name
```

```test
use std.net.dns

test "the name to ask for" {
    dns.reverse("192.0.2.7")? == "7.2.0.192.in-addr.arpa"
    dns.reverse("example.com") is Err(_)
}
```
