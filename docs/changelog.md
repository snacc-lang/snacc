# Changelog

## 0.1.0-alpha.1, not released yet
The first version.

- `==`, `hash`, `<` and `str` of a type that others see need `pub`: [modules](spec/modules.md).
- `pub(..)` refuses a name that is no module.
- A type without a value, and an arm of `T is` that is never taken, are refused.
- `Ok(x) := r else => r` gives back `r` as it was. It gave memory that was freed when `r` holds a list.

- `--guard` for `run`, `build` and `test` finds memory that `raw` or C uses wrongly, and says where it was allocated and freed: [raw](spec/raw.md#--guard).
- One executable of about 5 MB with the compiler, the library, the formatter, the test runner, the package commands and the language server in it. It compiles itself from its own sources.
- Runs on and writes programs for `x86_64-linux` and `aarch64-linux`. CI runs the suite on real machines for `x86_64-windows`, `aarch64-macos` and, with Rosetta, `x86_64-macos`.
- Short functions that call themselves are written out in themselves once, and answers that need no frame leave before there is one: recursion takes about two thirds of the time.
- `sort!` of integers goes by their bytes, about ten times as fast on random ones, and memory that one size of piece gave back serves another.
- A copy of more than 16 words onto a place that overlaps it lost a word, on ARM and with `--level v3`.
- `snacc nutshell` runs one expression after the other, on `std.terminal.line`, an editor for prompts.
- Sums stand in types, `Array(int, w * h)`, and constants of a file that are worked out, `size := 4 * 1024`: [generics](spec/generics.md#sums).
- Small fields share words: three `u8` take 4 bytes, and a variant without parts one.
- The language is in [spec](spec/README.md), and the [tour](tour.md) is the short way in.
- `std.compress` for gzip, zlib, deflate and Zstandard, with dictionaries and `compress.Packer` for many small texts, and `std.hash` with CRC-32, Adler-32, XXH64 and XXH3: [encoding](spec/encoding.md).
- JSON, hex, Base64 and binary stand together in `std.encoding`. `std.encoding.binary` reads and writes integers in bytes, in either order.
- `std.encoding.toml` reads and writes TOML 1.0 as JSON is, and `std.encoding.csv` reads rows and records from any reader: [TOML](spec/toml.md), [CSV](spec/csv.md).
- `snacc test --coverage` says which lines and arms the tests ran, and `--lcov FILE` writes that for tools: [tests](spec/testing.md#coverage). `snacc debug profile --flame FILE` draws a [flame graph](commands.md#flame-graphs).
- `snacc debug memory PATH` shows which calls hold the memory [when a program holds the most](commands.md#memory).
- `std.uuid` has versions 4 and 7, and `std.version` semantic versions and requirements like `>=1.2, <2`.
- `std.paths.glob` and `std.paths.ignore` match globs and `.gitignore` rules in linear time: [globs](spec/globs.md). They take the place of `paths.matches`.
- `use std.(fs, maps.Map)` takes several modules, `old := use other.reader` gives one another name, and a type can be used alone: [modules](spec/modules.md).
- `sys.signals` waits for signals: [process](spec/process.md).
- A program that is started, but for `run` without `stdin`, leads a process group that ends with it. `poll!` ends one that ran out of time, and `foreground` keeps one at the terminal.
- `fs.Stat` has `allocated`, `links` and `id`, and `lstat` looks at a link itself. `ansi.sanitize(text, one_line = True)` is for names of files, and `layout.pad` for columns with letters that take two cells.
- `json.print` of many small values takes about a seventh of the time.
- A part of a tuple takes the value behind a reference, as a name and an item of a list do: `xs.map((x) { (x, 1) })`.
- `Dir.symlink(to, link)` takes the target first. A `/` at the end of a path names a directory, and `io.TooManyOpen` is a kind of its own.
- `@Inline(Always)` and `@Inline(Never)` in front of a function: [functions](spec/functions.md#written-out-or-called).
- `@PerLevel` in front of a function compiles it for each level of the CPU, and the best one runs: [lanes](spec/lanes.md#for-each-level). `swizzle` of lanes, a search of `std.regex` for many words, BLAKE3 and ChaCha20 use it, so they need no `--level v3` to be fast.
- `std.secret.Secret(T)` holds a password, a token or a number that no text shows, no condition takes and nobody finds in memory later. `reveal()` is the only way out, of keys as well: [secret](spec/secret.md).
- `std.crypto`: SHA-2, SHA-3, SHAKE, BLAKE2b, BLAKE3, HMAC, HKDF, Argon2id, ChaCha20-Poly1305, XChaCha20-Poly1305, AES-GCM, AES-GCM-SIV, X25519, Ed25519, ECDH and ECDSA on P-256, P-384, P-521 and secp256k1, BIP 340, ristretto255, ML-KEM, X-Wing, ML-DSA and SLH-DSA: [hashes](spec/hashes.md) and [crypto](spec/crypto.md). `std.crypto.tls` is TLS 1.3 for clients and servers: [tls](spec/tls.md). Nobody outside has audited any of it.
- `std.date.zones` reads the time zones of the system: local time of a moment and back, with what is skipped or shown twice said, the zone of the system, and times with their distance from UTC: [time](spec/time.md#stddatezones).
- `print` ends the line itself. `print(text, end = "")` does not.
- Every error, panic and check has a code that goes from the subject to the problem, as in `call.argument.missing`, and `snacc explain CODE` shows a program that gives it: [refusals](spec/refusals.md).
- What the commands print is one design: errors as a frame with the source in color and places that can be clicked, tables as wide as the terminal, sizes and times with three digits, one line for what was done, and `-q` for results and problems only. `std.layout` has the tables for every program: [terminal](spec/terminal.md).
- A function that a file adds to a type counts for interfaces, and the items of a list can differ where an `any` is wanted: [interfaces](spec/interfaces.md).
- `snacc build --debug` writes what `gdb`, `lldb` and `perf` need to show lines, names and the way back to `main`, and `snacc debug assembly` shows machine code beside its source: [commands](commands.md).
- `snacc debug size --why NAME` says who needs a function and what would go with it.
- `snacc doc --html DIR` writes the documentation of the library or a package as a website, and `--guide FILE` adds your own pages of Markdown.
- `std.html` makes pages out of values, and refuses what a browser would read as another page: [html](spec/html.md).
- `std.markdown` reads CommonMark 0.31.2 with the tables and strikethrough of GitHub: [markdown](spec/markdown.md).
- `std.regex` has regular expressions with the syntax of RE2 and of the Rust crate `regex`, in linear time, and works out those of the source while building: [regex](spec/regex.md). `std.unicode` has the categories, scripts and case folding.
- `std.http` has a client with a pool, redirects and one timeout for a head, and a server with limits for all that a stranger can send: [http](spec/http.md).
- `http.Server` tells `served` of each answer, for a log, and ends well once its door gives nobody any more. A request has `peer()`, and `http.print_date` and `http.parse_date` are for the dates of headers: [http](spec/http.md).
- What moves out of a match on a name is told to match in a block, `{ name } is`, and a type of a module in the place of a variant with its name to leave out the module. `suspect.once` passes over a loop such as `tasks.over`, where leaving stops the others.
- A body with a length sends so many bytes of its reader, so a file that grows meanwhile no longer breaks the connection.
- `std.http` speaks HTTP/2 with whoever agrees on it, and has routes, forms, multipart, cookies and WebSocket: [web](spec/web.md).
- `std.crypto.noise` has the patterns NK, XX and IK of the Noise protocol: [noise](spec/noise.md).
- `std.bench` measures functions and compares with an earlier run: [bench](spec/bench.md).
- `testing.counterexample` tries a function with values by chance and gives the simplest one for which it fails: [tests](spec/testing.md).
- A package is an acorn: a directory with an `acorn.sn`. `snacc acorn` adds, updates and fetches them into the burrow: [packages](spec/packages.md).
- `snacc util info` and `snacc acorn update --check`.
- `snacc eval '6 * 7'` prints the value of an expression.
- `snacc test` repeats tests, lists them, shows the slowest and writes JSON or a JUnit report.
- `--watch` runs `run`, `check` or `test` again when a file changes, and `fs.Dir.watch` waits for one in a program: [commands](commands.md).
- A match that is not complete names the arms that are missing, and `check --fix` writes them. A name that is only spelled almost so is offered and never written: `guess` in the JSON of a refusal.
- `snacc check` finds much more than errors: checks in seven layers, each with a level that `acorn.sn` chooses, and most with a fix: [checks](spec/checks.md).
- `std.log` writes log lines with fields, `std.urls` takes URLs apart, and `std.terminal` reads keys and draws on the whole screen.
- `std.c` calls functions of C libraries, with callbacks and records by value: [C](spec/c.md).
- `@c.Variadic` declares a function of C that takes any number of values, such as `printf`: [C](spec/c.md#any-number-of-values).
- `snacc util bindings` writes the declarations for a C header: [C](spec/c.md#from-a-header).
- A shift of lanes by a known number is one instruction.
- `snacc format` keeps lines at 100 characters, or what `acorn.sn` says: [format](spec/format.md).
- Editors get errors, completion, renames and hovers from `snacc lsp`: [editors](editors.md).
- The license is the Boost Software License 1.0, which asks nothing of compiled programs. Some modules of `std` come from others and keep their terms: [THIRD-PARTY](../THIRD-PARTY).

- `snacc check --fix` writes only what the line already means: never a `return`, a `panic`, a lossy conversion or a discarded result. An unused value that does nothing is removed whole.
- `std.cli` has `cli.Positive` and `cli.Duration`, and `snacc test --timeout` takes a time such as `500ms`: [cli](spec/cli.md).
- `snacc check` asks a `main.sn` for its `main`, and a project without `acorn.sn` has no packages rather than a missing file.

Known gaps:
- A `.0` version: programs that work today may need changes for the next one. Pin the version you use.
- Building and checking for another target takes about as long as for the host where the compiler runs on Linux. A constant that is a NaN has the same bits whoever worked it out.
- `sys.stdin.is_piped()` says whether somebody gives a program something there, and `Captures.expand("$2 $1")` of `std.regex` what a replacement gives for one match: [system](spec/system.md), [regex](spec/regex.md).
- A search of `std.regex` for a word in any case, for one of up to four words, or for a sign with a digit behind it, is about ten times as fast on x86-64 without `--level`.
- `\b{start-half}` and `\b{end-half}` do not match beside a byte that is part of no character, as in Rust, `[a&&b]` is allowed with `linewise`, and `@cli.Short('0')` works.
- `std.bytes` searches a `List(u8)` in place, `std.encoding.utf16` reads and writes UTF-16, and `push_rune!` adds a character to bytes: [std](spec/std.md#stdbytes), [encoding](spec/encoding.md#stdencodingutf16).
- `Dir.read_into` and `File.read_into` fill a list that is there. `fs.Entry` has a `kind` in the place of `is_link`, `fs.Stat` has `accessed` and `created`, and an `fs.Reader` can `canonicalize`: [files](spec/system.md#stdfs).
- `json.print` writes no spaces without an indent, and `@json.Omitted` leaves out what is `None`: [json](spec/json.md).
- `@cli.LastOf(word)` lets the last option count, and `@cli.Dashed` takes a value that begins with `-`: [cli](spec/cli.md).
- `sys.tasks.pool` shares work that leads to more work: [concurrency](spec/concurrency.md#taskspool).
- `Searcher.find_all!`, `List.generate`, `ansi.Style` with `Colors.begin` for bytes, and `caseless` and `braces` for [globs](spec/globs.md).
