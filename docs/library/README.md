# The standard library

`std` comes with the compiler, and a file asks for a module of it by name:

```
use std.maps

ages := () -> maps.Map(str, int) { maps.Map.from(&[("ann", 31), ("ben", 27)]) }
```

Only what is used goes into a program. A few names are there without `use`, such as `List`, `Option` and `panic`: [core](core.md). What reaches outside of a program needs a part of [`System`](../language/system.md), which only `main` is given.

`snacc doc NAME` shows a module or a function in the terminal, as in `snacc doc strings`.

## Text
| Module | For |
|---|---|
| [std.strings](text/strings.md) | searching, splitting, trimming and joining strings |
| [std.bytes](text/bytes.md) | searching a list of bytes |
| [std.regex](text/regex.md) | regular expressions in linear time |
| [std.unicode](text/unicode.md) | categories, scripts and case folding |
| [std.diff](text/diff.md) | what changed between two texts |
| [std.html](text/html.md) | pages as values, with text escaped where it stands |
| [std.markdown](text/markdown.md) | CommonMark as a tree, and as a page |

## Data formats
| Module | For |
|---|---|
| [std.encoding.json](formats/json.md), [stream](formats/stream.md) | JSON to and from any type, and many documents in a row |
| [std.encoding.toml](formats/toml.md) | TOML to and from any type |
| [std.encoding.csv](formats/csv.md) | rows, and records by the names in the header |
| [std.encoding.dotenv](formats/dotenv.md) | `.env` files |
| [std.encoding.binary](formats/binary.md) | integers in bytes |
| [std.encoding.hex](formats/hex.md), [base32](formats/base32.md), [base64](formats/base64.md), [utf16](formats/utf16.md) | bytes as text, and text as bytes |
| [std.encoding.record, std.encoding.problem](formats/custom.md) | a format of your own |
| [std.compress](formats/compress.md) | DEFLATE, zlib, gzip and Zstandard |
| [std.archive](formats/archive.md) | tar and zip |
| [std.hash](formats/hash.md) | hashes for tables, and checksums such as CRC-32 and XXH3 |
| [std.uuid](formats/uuid.md) | UUIDs of versions 4 and 7 |
| [std.version](formats/version.md) | semantic versions and requirements on them |

## Collections
| Module | For | Cost of one step |
|---|---|---|
| [std.lists](collections/lists.md) | `map`, `filter` and the rest, on any list | |
| [std.ranges](collections/ranges.md) | `map`, `filter` and the rest, on a range | |
| [std.sort](collections/sort.md) | stable sorting | |
| [std.maps](collections/maps.md) | `Map` and `Set`, which keep the order in which things came | constant on average |
| [std.heap](collections/heap.md) | always taking the least next: a priority queue | grows with the logarithm |
| [std.deque](collections/deque.md) | adding and taking at both ends | constant on average |
| [std.btree](collections/btree.md) | keys in order: ranges and nearest keys | logarithm, and a shift within a block |
| [std.bitset](collections/bitset.md) | a set of small numbers | constant |
| [std.lru](collections/lru.md) | a cache of a fixed size | constant |
| [Side by side](collections/methods.md) | which methods each of these has | |

## Numbers
| Module | For |
|---|---|
| [std.numbers](numbers/numbers.md) | `min`, `clamp`, powers, bits, and sums that say when they do not fit |
| [std.floats](numbers/floats.md) | powers, logarithms and angles |
| [std.floats.digits](numbers/digits.md) | floats as text and back, exactly |
| [std.big](numbers/big.md) | integers and decimals of any size |
| [std.stats](numbers/stats.md) | mean, spread and quantiles |
| [std.random](numbers/random.md) | numbers from the system, and from a seed |

## Files, processes and C
| Module | For |
|---|---|
| [std.fs](system/fs.md) | files and directories, and [what changes](system/track.md) below one |
| [std.io](system/io.md) | streams, and the error that all of these share |
| [std.paths](system/paths.md) | paths as strings |
| [std.paths.glob, std.paths.ignore](system/glob.md) | patterns over paths, and the rules of `.gitignore` |
| [std.process](system/process.md) | other programs, variables of the environment, [signals](system/signals.md), and how to [lend less](system/less.md) of a right |
| [std.c](system/c.md) | functions of C libraries |
| [std.hardware, std.boards](system/hardware.md) | a machine without an operating system |

## Terminal
| Module | For |
|---|---|
| [std.cli](terminal/cli.md) | command lines that are read into a type |
| [std.cli.settings](terminal/settings.md) | the same options from a TOML file |
| [std.ansi](terminal/ansi.md) | colors and links |
| [std.layout](terminal/layout.md) | tables, shares and sizes for people |
| [std.log](terminal/log.md) | log lines with a level and fields |
| [std.terminal](terminal/terminal.md) | keys one by one, the whole screen, and a terminal [for another program](terminal/raw.md) |
| [std.terminal.line](terminal/line.md), [ask](terminal/ask.md), [progress](terminal/progress.md) | a prompt, questions, bars and spinners |
| [std.terminal.editing](terminal/editing.md) | what each key does to a text, for a field of your own |

## Time
| Module | For |
|---|---|
| [std.time, std.date](time/time.md) | clocks, lengths of time and dates |
| [std.date.zones](time/zones.md) | time zones |

## Concurrency
| Module | For |
|---|---|
| [std.parallel](concurrency/parallel.md) | work on all cores |
| [std.tasks](concurrency/tasks.md) | work that waits, many at once |

## Network
| Module | For |
|---|---|
| [std.net](network/net.md), [sockets](network/sockets.md) | TCP, UDP and Unix sockets |
| [std.net.dns](network/dns.md) | the records of DNS: mail servers, texts, services and the rest |
| [std.net.ip](network/ip.md) | addresses and networks |
| [std.urls](network/urls.md) | URLs and their parts |
| [std.http](network/http.md) | a client and a server, HTTP/1.1 and HTTP/2 |
| [std.http, routes](network/routes.md) | which handler answers which path, shared state, errors as answers |
| [std.http, forms](network/web.md) | forms, uploads, cookies and WebSocket |
| [std.http, sites](network/site.md) | files, caching, events, rates, and a client with cookies and retries |
| [std.crypto.tls](network/tls.md), [x509](network/x509.md) | encrypted streams, and certificates |
| [std.http over QUIC](network/http3.md) | HTTP/3, for the same client and server |
| [std.quic](network/quic.md) | many streams in one connection over UDP. Not settled yet |

## Cryptography
[Which one to take](crypto/README.md) says more, and what has not been audited.

| Page | For |
|---|---|
| [sealed messages](crypto/sealed.md) | ChaCha20-Poly1305, AES-GCM, AES-GCM-SIV |
| [keys](crypto/keys.md), [secret](crypto/secret.md), [constant](crypto/constant.md) | keeping secrets out of texts, memory and timing |
| [hashes](crypto/hashes.md), [blake](crypto/blake.md), [hmac](crypto/hmac.md), [passwords](crypto/passwords.md) | SHA-2, SHA-3, SHA-1 for old protocols, BLAKE2b, BLAKE3, HMAC, HKDF, Argon2id |
| [agreement](crypto/agreement.md), [encapsulation](crypto/encapsulation.md) | X25519, ML-KEM, X-Wing |
| [signatures](crypto/signatures.md) | Ed25519, ML-DSA, SLH-DSA |
| [curves](crypto/curves.md), [448](crypto/curve448.md), [rsa](crypto/rsa.md) | what others ask for |
| [hpke](crypto/hpke.md) | encrypting to the holder of a public key |

## Tests and tools
| Module | For |
|---|---|
| [std.testing](testing.md) | stand-ins for the world, values by chance, panics |
| [std.check](check.md) | checks of your own |
| [std.bench](../tools/bench.md) | how long functions take |
| `std.package` | what `package.sn` is written with: [packages](../tools/packages.md) |
