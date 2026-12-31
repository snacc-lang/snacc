# The snacc language

[Start](../start.md) with installing and a first program, then the [tour](../tour.md) and the [cookbook](../cookbook/README.md). How it is used from a shell is in [commands](../commands.md). The compiler in `compiler/` is written in it and compiles itself.

| File | Answers |
|---|---|
| [philosophy](philosophy.md) | What decides every close call |
| [syntax](syntax.md) | Names, casing, lines, symbols, keywords, operators, grammar |
| [values](values.md) | Definitions, variables, integers, `str`, lists, tuples |
| [lanes](lanes.md) | `Simd(T, n)`: many numbers at once |
| [types](types.md) | Records, variants, functions on types |
| [interfaces](interfaces.md) | What a type can do, as a bound or behind `any` |
| [generics](generics.md) | Parameters that are types or values |
| [control](control.md) | Blocks, arms, `if`, `is`, `for`, `while`, leaving |
| [errors](errors.md) | What can fail: `Result`, `?`, saying more, `main` |
| [functions](functions.md) | Functions, calls, `!`, surrounding names, the outside world |
| [compile](compile.md) | `@`: what is worked out while compiling |
| [reflection](reflection.md) | `T is`, `T.variants`: generic code that asks what a type is |
| [references](references.md) | Moving, copying, `&`, `&mut`, `Rc` |
| [testing](testing.md) | `test`, asserts, what a failed one says |
| [bench](bench.md) | How long functions take, and whether a change made them faster |
| [modules](modules.md) | Files, conventions, the shape of the standard library |
| [format](format.md) | The layout, its settings, and what editors get |
| [packages](packages.md) | What others see of a directory, and what a program consists of |
| [library](library.md) | Every name that is there before you write anything |
| [lists](lists.md) | What `std.lists` and `std.sort` add to a list |
| [collections](collections.md) | Heaps, queues, ordered maps, bit sets and LRU caches |
| [stats](stats.md) | Statistics of floats |
| [archive](archive.md) | Tar and zip |
| [ip](ip.md) | IP addresses and networks |
| [dotenv](dotenv.md) | `.env` files |
| [big](big.md) | Integers and decimals of any size |
| [html](html.md) | Pages as values, with text escaped where it stands |
| [markdown](markdown.md) | CommonMark as a tree, and as a page |
| [cli](cli.md) | Command lines that are read into a type |
| [json](json.md) | How values are read from JSON and written as it |
| [toml](toml.md) | How values are read from TOML and written as it |
| [csv](csv.md) | Rows of CSV, and records by the names of the header |
| [uuid](uuid.md) | UUIDs of versions 4 and 7 |
| [version](version.md) | Semantic versions and requirements on them |
| [globs](globs.md) | Patterns over paths, and the rules of `.gitignore` |
| [log](log.md) | Log lines with a level and fields |
| [terminal](terminal.md) | Keys one by one, prompts, and the whole screen |
| [regex](regex.md) | Regular expressions in linear time |
| [urls](urls.md) | URLs, their parts, and references to them |
| [std](std.md) | What comes with the compiler and is asked for |
| [encoding](encoding.md) | Integers in bytes, checksums, compression, and bytes as text |
| [concurrency](concurrency.md) | `std.parallel`: work on all cores, `sys.tasks`: work that waits |
| [floats](floats.md) | `std.floats`: powers, logarithms and angles |
| [system](system.md) | Files, the network and the rest of the world, and who may touch them |
| [sockets](sockets.md) | UDP and Unix sockets |
| [quic](quic.md) | Many streams in one connection over UDP |
| [hashes](hashes.md) | SHA-2, SHA-3, BLAKE2b and BLAKE3, codes with a key, keys out of a secret, and passwords |
| [curves](curves.md) | X448, Ed448, P-256, P-384, P-521 and secp256k1: ECDH, ECDSA and Schnorr signatures |
| [http](http.md) | HTTP/1.1 and HTTP/2: a client and a server |
| [web](web.md) | Routes, forms with and without files, cookies and WebSocket |
| [site](site.md) | Files, ranges, caching, packing, events, logins, rates, and a client with cookies, retries and a proxy |
| [tls](tls.md) | Streams that nobody in between can read or change |
| [x509](x509.md) | Certificates and PEM |
| [formats](formats.md) | How a format of your own reads types and says errors |
| [rsa](rsa.md) | Signatures of RSA |
| [ristretto255](ristretto255.md) | A group of a prime order, to build protocols on |
| [hpke](hpke.md) | Messages for the holder of a public key |
| [noise](noise.md) | Connections between programs that know each other's keys |
| [secret](secret.md) | `Secret(T)`: what no text shows, no `if` takes and nobody finds in memory later |
| [crypto](crypto.md) | Sealed messages, AES, key agreement, ML-KEM, X-Wing, ML-DSA, SLH-DSA and signatures |
| [process](process.md) | Other programs, and the variables around this one |
| [time](time.md) | Clocks, lengths of time, dates and time zones |
| [c](c.md) | `std.c`: calling libraries of C |
| [raw](raw.md) | Memory by its address: the rules, and `--guard`, which finds what breaks them |
| [machine](machine.md) | How `+` is defined |
| [examples](examples/) | `std` in use, mostly one page per module. Without one: `std.package`, `std.encoding`, `std.os`, `std.pointers` |
| [checks](checks.md) | What `snacc check` says of a program that is right, and how a package chooses |
| [refusals](refusals.md) | Every way a program is refused or panics, with its code |

```
// A token of the source.
Token := Number(int) | Name(str) | End

digit := (c: u8) -> bool { '0' <= c and c <= '9' }

show := (token: Token) -> str {
    token is {
        Number(n) => "number {n}"
        Name(s)   => s
        End       => "end of file"
    }
}

// Reads the number starting at `from`. Gives its value and where it stops.
number := (source: str, from: int) -> Option((value: int, end: int)) {
    Some(first) := source.get(from) else => None
    not digit(first) => None

    mut value := 0
    mut at := from
    while source.get(at) is Some(c) and digit(c) {
        value = value * 10 + (c - '0')
        at = at + 1
    }
    Some((value = value, end = at))
}
```
