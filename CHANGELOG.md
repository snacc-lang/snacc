# Changelog

## 0.1.0-alpha.2, 2027-01-02
Please update from alpha.1: two of its mistakes give wrong results without a word.

- **Wrong sums on x86-64.** Adding up a `List(i32)` into an `int` gave a wrong number, from four items on.
- **Freed memory could be read without `raw`.** The borrow checker let several rare shapes pass, such as a copy of what a call points at: after `q := same(&p)`, where `p` holds `&xs`, `xs` could change while `q` still read it. They are refused now.

Two more are about other people's code:

- `snacc doc --html --guide` could put a Markdown file from elsewhere on your machine into the website, through a link in a package.
- `snacc package add ADDRESS --at COMMIT` took a commit of a fork for one of the original.

**What is new**

- Rights get smaller in one line: `sys.net.only(&["api.org:443"])?` reaches these places alone, and `sys.net.public()` only the public internet. The same goes for `sys.process.only`, `sys.env.only`, a directory that can only be added to (`fs.Adder`) and one with a limit (`dir.limited`).
- `package.sn` says what each package can be given, such as `takes = ["fs.Reader"]`, and no update gets more by itself.
- Interfaces fit together: a record can hold any clock or any output without a type parameter, and `&sys.stdout`, a file or a stream is lent where an interface is wanted.
- Renaming, completion and `check --fix` are faster and no longer leave broken files.
- A program whose tasks all wait for each other says so, and where each one waits. `sys.tasks.within(time, () { .. })` gives any work a limit.
- A field can move out of a record while the rest stays, and the borrow checker knows which field borrows what.
- Programs are faster: sorting, UTF-8, regular expressions, hashes, and servers over HTTP. HTTP/3 uses every core.

**What breaks**

Old programs may be refused, each with what to write instead. The ones that most people will meet:

- Many names of the library changed so that the same thing has the same name everywhere: `find(x)` takes an item and `find_by` a function, `count` is `count_by`, a set has `add`. `snacc check --fix` writes the new ones.
- `10M` on a command line is ten million, and `10Mi` what it was.
- A value behind an interface is not copied unless the interface asks for `copy`. Put it in an `Rc`.
- Keys and codes of `std.crypto` have types of their own, and `from_pem` takes bytes.
- `http.Client.only` is `sys.net.only`, and `sys.net.unix` is `dir.socket`.
- `i64` is gone, it was a second name for `int`.
- `check --fix` removes unused names only with `--only unused`, and a package for others is `package new DIR --owner NAME`.
- One changes what a program does without a word: where a function wants a `&int`, `f(n, { n = 3, 1 })` gets the `n` from before the change.

### Security
- A private key read from PEM was decoded in a time that depended on its last letters, and copies of it stayed in free memory. Both are gone.

### Added
- `Child.cpu()` says how much CPU time a program used, and `process.Options.cpu` limits it: [CPU time](https://github.com/snacc-lang/snacc/blob/main/docs/library/system/process/cpu.md).
- Date layouts read and print `%hour12` with `%ampm`, and numbers without a zero in front, as in `%-day`.
- JSON and CSV read and print `big.Int` and `big.Decimal` with all their digits.
- `snacc package tree` shows in `takes` what each package can be given to touch something, such as `fs.Reader` or `net.Net`, and `raw by NAME` for one that uses a package with `raw`.
- The check `unused.raw` warns about a `raw = True` in `package.sn` that no file of that package needs, and `--fix` takes it out.
- `sys.net.only(&["api.org:443", "10.0.0.0/8:5432", "[::1]:*"])?` gives a `Net` that reaches these places alone: in TCP, UDP, QUIC, HTTP and DNS, after a redirect, through a proxy, and where a server names another port for HTTP/3. What is elsewhere is `io.Outside`, and a name that is not listed is not even looked up.
- `std.secret.text` writes a secret as Base64, Base32 or hex and reads one, in a time that depends on its length only. What comes out is a `Secret` again. `suspect.secret` tells when a secret goes to `base64`, `base32` or `hex` of `std.encoding`, which look it up in tables.
- A test of a type parameter for an interface finds what the names of the interface stand for: where `T is Listed(I)` holds, `I` is a type.
- `dir.set_mode(path, mode)` changes the mode of a file or a directory.
- `std.http`: `request.peer_certificates()` has the certificates that a client showed, for a `tls.Server` or `quic.Server` with `clients`.
- `std.crypto.tls`: `Identities` holds certificates by name. `tls.Server` and `quic.Server` take one as `identities`, show the one for the name that a client wants, and see one that is `put` in while they run, so a certificate can be renewed without a restart.
- `std.http`: `http.Timeouts(whole = ..)` is a time for a whole request, with its redirects, `retry` and the reading of its body.
- `std.archive`: `archive.unpack(&mut reader, &dir)` writes all members of a tar or zip into a directory. Nothing gets out of the directory: a path or link that leads out of it, or a path through a link, is `archive.Unsafe`. More than `most` bytes, 1 GiB unless said, are `TooLarge`.
- A release is taken back by naming it with a reason in the `about` of a newer one: `retracted = [package.Retracted("1.2.0", "loses data")]`. `add` and `update` do not choose it, and who has it is told why.
- A second name for a type can have parameters of its own, also for a record or variant type: `Reply(T) := Result(T, str)`, then `Reply(int)`. Before, only the name of a function type could.
- A closure can take apart what it is given where it names it: `sorted_on(((word, n)) { (-n, word) })`.
- `snacc run tests --broken COUNT` breaks the compiler in one place at a time and tells what the suite does not notice.
- Where a type lacks an interface, the error also names the type beside that interface that has it: `Secret.from(..)` for plain bytes where a key is asked for.
- `snacc test --secrets` also holds ECDSA and ECDH over P-384 and P-521, the numbers that ECDSA and X-Wing draw, new keys of SLH-DSA, and the handshake of a TLS server to the same time for any secret.
- The check `unused.shadowed` says which block of yours is hidden in that way.
- `sys.net.public()` gives a `Net` that reaches only what is out in the world, whatever a name resolves to. It is for a program that fetches addresses of strangers: the address is judged after the lookup, right before each connection, also behind a redirect. Through a proxy it asks for addresses only.
- `ip.is_global(&address)`, by the registries of IANA.
- `snacc package add` writes into the line of a package what it can be given, such as `takes = ["fs.Reader"]`. `add` and `update` pass over a release that takes more, until somebody changes that line, and `snacc package fetch` ends with 1 when a package takes more than its line says.
- On ARM, a thread that seals, signs, agrees on a key or makes a code with `std.crypto` asks the CPU to take the same time for any numbers (`PSTATE.DIT`), on Linux where the CPU has it and on macOS. On a Neoverse V2 nothing got slower.
- In generic code a `&C` with `C: time.Clock` can be given as a `&any time.Clock`, and so for every interface. A record can keep the clock, the network or the output without a type parameter for it.
- An `any` can hold what has a `drop`, such as an open file, and a `&any` can be lent of what holds references: `&sys.stdout` is a `&any io.Writer`, and a `&file` or a `&net.Stream` a `&any io.Reader`.
- `risk.system` is a note for every function that takes all of `System` and needs one or two parts of it, and a warning for what a `package.sn` shows. `snacc check --fix` narrows the function and everybody who calls it, in all files at once or not at all.
- A suggestion can change several places, and an editor applies all of them together.
- `std.crypto.refusals`: `checked` says why a file is not the key that was wanted, for packages with keys of their own. The reasons also name secp256k1.
- The suite traces the signature of one small tree of each kind of SLH-DSA, with SHA-256, SHA-512 and SHAKE256, for the same time with any secret.
- `unused.shadowed` also speaks at a call that gets the function of the type's module where a package
  that the file uses adds one of the name, and says which of the two is called.
- When every task and `main` wait for each other, and nothing else can end that, the program panics and shows where they wait. Before, it hung. A program stays quiet while anything else can still wake a task: a timeout, a file, a socket, another program, a signal or a function of C.
- `sys.tasks.within(time, () { .. })` gives one time to all that a function does, with the tasks it starts. The error is `io.TimedOut`.
- `sys.tasks.finish(time, () { .. })` lets a task finish something when it is stopped, such as a goodbye or a rollback.
- `sys.env.only(&["HOME", "LANG"])` shows these variables alone. Whoever gets it does not learn of the others, neither their values nor their names.
- `sys.process.only(&["git"])?` starts these programs alone. They are looked up once, so a `PATH` that changes later brings in no other. What is started still has every right of the user.
- `fs.Adder`, an interface for who may only add to a directory: a new file with `add`, more behind a file with `append`, and `make_dir`. Nothing that is there can be changed, renamed or removed through it. A `Dir` has both functions too.
- `dir.limited(bytes)?` is the same directory, through which at most so many bytes are written, all files and all that comes from it together. For uploads, and for the archives of strangers.

### Changed
- `c.read_str(p)` is now `c.Text.read(p)`, beside the other functions of `c.Text`.
- A C record that ends in a flexible array can no longer be passed by value, since C compilers pass it in different ways: pass a `c.Pointer` to it.
- `snacc format` puts the comments of neighbouring lines in one column, two spaces behind the longest line.
- `run`, `build` and `test` say in one line at a terminal how many warnings and notes `snacc check` has.
- `check` also finds `sorted`, `sorted_by` and `sorted_on` of a list that nobody uses afterwards, and `--fix` sorts it in place.
- A program can no longer give a type of the library a `str` of its own: strings passed it by without a word.
- A condition behind a pattern has the rule of every other: `Some(n) and (n < 0 or n > 9)` needs its parentheses.
- `T is Type`, `T is Interface` and `f.attr()` say no, and give nothing, for a type that holds a right, a function or an `any`. Nobody learns behind a `&fs.Reader` that it can write as well. Take what you need as a parameter with its own type instead.
- `c.errno()` and `c.set_errno()` are only for files that may use `raw`.
- `tasks.Semaphore.new(n)` is `sys.tasks.semaphore(n)`, since waiting for one needs the right to.
- `big.Int.parse` and `big.Decimal.parse` take no `_` between digits and no `+` in front, as `int.parse` and `f64.parse` always did.
- `std.http`: a server answers 421 to a whole URL with `https` over a connection without TLS. `request.url.scheme()` was `https` then.
- `std.markdown`: headings have ids in a page only with `ids = Some("")`, or `Some("a-")` for a text in front of each. Without it a link to `#name` is written as its text. A comment of a stranger could stop a page before, with an id that was there or a link to one that was not.
- `std.compress`: a `Decoder` refuses Zstandard that looks back more than 8 MiB, with an `io.TooLong`. `window` allows more. A frame of a few bytes could ask for a gigabyte before.
- A Unix socket belongs to a directory: `dir.socket("app.sock")?` in place of `sys.net.unix(path)`, which is gone. It can listen and connect, and cannot leave that directory, also when somebody swaps a link or a directory meanwhile. A link under the name itself is `BadPath`. `sys.net` reaches no file anymore.
- The packages `postgres` and `redis` need `files = Some(&dir)` for a server behind a Unix socket.
- **Breaks programs:** a name in a pattern that is the name of another field is refused, as in `Size(height, width) := s` for a `Size := (width: int, height: int)`: each got the value of the other.
- **Breaks programs:** `copy()` also copies what a reference in an `Option` points at: `all.get(id).copy()` is an `Option(Note)`. Who wants the same reference again needs no `copy()`.
- An argument of a copied type, written without `&`, is read where it stands, whether the function wants a value or a `&`. So `all.set(note.id, note)` is right.
- **Breaks programs without a word:** where a function wants a `&int`, `f(n, { n = 3, 1 })` now gets the `n` from before the change, as it always did where an `int` is wanted. `f(&n, ..)` still gets the new one.
- A literal beside a wrapping operator has to fit the type of the other side: `n +% 300` with a `u8` is refused, where it was worked out as an `int`. Write `int(n) +% 300` for that.
- `update` and `update --check` end with 1 when an address does not answer or a newer release is broken, and keep that package as it is.
- `http.Client.only(&hosts)` and `http.Outside` are gone. Give the client a smaller `Net` in their place: `http.Client.new(&sys.net.only(&["api.org:443"])?, ..)`.
- `io.Outside` reads `outside of what this right reaches`, since it is about the network too. It was `path escapes the directory`.
- **Breaks programs that name `hmac.Digest` for what HMAC gives.** `hmac.of` and `hmac.Hasher` give an `hmac.Code(n)` and no longer an `hmac.Digest(n)`. Its `bytes()`, `str()` and `==` are the same, and `hmac.Code.parse(text)` and `.from(bytes)` read the code that somebody sent. A hash of your own still gives an `hmac.Digest`.
- A program that uses JSON or CSV no longer reads `std.big` unless it uses it.
- Faster: `is_utf8` and everything else that checks UTF-8 takes blocks of 32 bytes, 5 to 16 times as fast where letters are not ASCII and about 2.5 where they are. Counting characters too.
- Faster: `find`, `find_last`, `count` and `split` by one byte, `trim` and `join` take 15 to 90 % less time.
- Faster: `sort` of 100 or more integers or floats takes 25 to 60 % of the time, and `sort_by`, `sort_on` and the sort of strings up to half less.
- Faster: `reversed` of a list of plain items copies it and turns it round, 3 to 4 times as fast for bytes.
- Faster: JSON with much white space or many letters that are not ASCII parses in up to a third less time.
- Faster: `hex` and `base64` parse a few bytes in half the time, and print in 10 to 25 % less.
- `snacc lsp` answers its first question in about a quarter of the time: the library that it puts on the disk for an editor is written once, and not at each start.
- Faster: a string that grows by `out = "{out}.."`, or a field of a record that does, moves into what it becomes. Threads do not count its owners for that, and a number in a string is not counted either.
- Smaller: memory comes in four sizes for each power of two, where it was one. 100_000 pieces of 520 bytes take 64 MB instead of 102.
- Smaller: a list begins with what it is asked for, and then has twice as much each time it grows, where it could be four times.
- Smaller: memory that pieces from 8 KiB to half a span gave back serves other sizes too, before more is taken from the system.
- Faster: a string with pieces or numbers in it is put together with a quarter fewer instructions.
- Faster: on Linux a program looks for the clock when it first asks for the time. One that never asks starts with 1,400 instructions instead of 3,300, and is 2 KB smaller.
- `std.http`: heads are read and written without copies, in a server and in a client. A small request over HTTP/1.1 costs a server a third fewer instructions of its own: 29,800 and not 44,950 on x86_64, 27,000 and not 42,900 on ARM. On one core of a Neoverse that is 16% more requests a second.
- `std.http`: a server keeps the timeouts of a connection itself and no longer tells the system about them, and asks for the next connection before it waits for one. A request with a connection of its own takes 20 calls of the system and not 26.
- `std.http` and `std.crypto.tls`: a large body is sent without two copies of it, three over TLS. An answer of 100 kB takes a server a third fewer instructions.
- `std.http`: a server makes the URL of a request out of the host and the target as they came, where it joined both to one text and read that again, and a host without escapes is checked once. A small request takes it and its client 18% fewer instructions on x86_64 and 15% fewer on ARM.
- **Breaks scripts:** `check --fix` removes an unused name only with `--only unused`, and while there are errors it repairs only those.
- An `fs.File` that was opened to read refuses `set_mode`, `set_executable` and `set_times` with `io.Denied`, as it does `write`. Open it with `fs.Append`, or use `dir.set_mode`.
- `process.Options` has no `confined` any more. Only the compiler used it.
- `--guard`, and so `snacc test --guard`, is up to twice as fast where a program takes and gives back large pieces of memory.
- Faster: a regular expression that begins with a digit, or another of a few rare characters, finds them 3 to 5 times as fast.
- Faster: `xxh64.of` of 8 bytes takes a quarter of the time, and CRC-32, CRC-32C and CRC-64 of long input a third to a half less on ARM and Intel (5 to 8 % more on AMD Genoa).
- Faster: SHA-256 of 64 bytes takes 40 % less time, HMAC 20 % and SHA-512 and SHA-1 15 %: the end of a hash is written at once.
- Faster: unpacking 1 kB of DEFLATE takes a fifth less time, since the tables of its codes are made in one go.
- Faster: `List.search` takes 20 to 40 % of the time in lists of up to 10 000 items, and a `TreeMap` of 1000 keys finds one in half the time on ARM and Intel. A list of 160 MB is searched a quarter slower.
- A variant is as visible as its type. One of a type without `pub` could be made and matched in other files, by its name alone or behind the type, and is refused now. Give the type a `pub`, or a second name that has one.
- The condition of an arm is asked for each way of a `|` that fits, as in Rust: `(1, 9)` fits `(n, _) | (_, n) and n > 5`. It was asked for the first way only.
- `T is (A, B)` no longer holds for a tuple with names, which is another type. Write `T is (x: A, y: B)` for that.
- A loop that reads what its last round wrote, such as `row[i] = row[i - 1] + cost`, keeps that value in a register. An edit distance takes half the time on ARM, and a tenth less on x86-64.
- An `Option` that is made and asked in one place is not asked again when only some of its ways know the answer.
- Values that go around a loop stay in their register or their word of the frame, without a move on each round.
- Divisions and remainders by a constant take fewer instructions when the number is known to be small, and what `%` leaves is known to be small too. So overflow checks and sign corrections behind `%` go where they cannot fail.
- The BLAKE2b and BLAKE3 hashers wipe themselves when dropped, so one with a key fits in a `Secret`. Breaking: they have no `copy()` any more.
- The borrow checker refuses fewer programs that are right: [references](https://github.com/snacc-lang/snacc/blob/main/docs/language/references.md).
  - A new value for a name frees what only the old one borrowed: after `r = &ys`, `xs` can change.
  - A function written in a block borrows only the fields it names: `self.items.retain((x) { x < self.limit })`.
  - A number or another part that holds no reference can still be read and changed after the borrow of its record ended: `p.at` of a `Parser(&text, 0)`.
- A refused borrow more often says what to write, as a fix the editor can apply: loop over a copy, take the value or a copy of an item, take an item out with `replace`, or define a name in the inner block.
- `std.http`: `Rate.answer` counts all addresses of one IPv6 network of 64 bits together. Whoever had one of those networks had as many counts as they wanted.
- `std.http`: `body`, `copy` and `download` of an answer end with `io.TimedOut` when 16 KB take longer than the `body` timeout. A server that sent a byte now and then could hold them for ever. `read` still waits for news that come now and then.
- `bench.measure` takes `&sys.clock` and no longer all of `System`.
- `progress.open` takes `&sys.stderr, &sys.clock, &sys.env` and no longer all of `System`, and so draws on any `io.Output`.
- **Breaks scripts:** `package new DIR` is always a directory. A package for others is `package new shapes --owner ann`, no longer `package new ann/shapes`.
- `std.http`: no more workers of a server work at once than there are cores, over HTTP/1.1 and HTTP/2. The others wait, and come in when one waits for something or takes longer than 10 ms. On one core of a Neoverse the slowest of 100 answers took 139 ms with 64 busy connections, and takes 1 ms now, at the same number of requests a second.
- `std.http`: on Linux the head of a large message says that the rest follows at once, so it is no packet of its own. An answer of 100 kB takes a server 15% fewer cycles on a Neoverse.
- A tag that was deleted no longer breaks who depends on the version through another package, as long as a branch or a tag still leads to its commit. A warning says that it is gone.
- A record with one part is compared and hashed as that part, without a call.
- **Breaks programs:** `m.functions` is gone, a loop over the functions of a module. List them yourself, as in `[("copy", copy), ("list", list)]`.
- **Breaks programs:** `i64` is gone, which was a second name for `int`.
- **Breaks programs:** `Metres := (f64)` is refused. It looked like a type of its own, and was only a second name: write `Metres := f64` for that, or `Metres := (value: f64)`.
- The page of `std.lru` says what it is for and its rules; what each function does is in its doc comment, and so in `snacc doc lru`.
- `std.crypto`: `seal` of `chacha`, `gcm` and `gcmsiv` takes its nonce away instead of borrowing it, and a nonce has no copy, so that one cannot seal two messages. This breaks programs: write `seal(&key, nonce, ..)` for `seal(&key, &nonce, ..)`, and make one for each message.
- `x25519`, `x448` and `ecdh`: `shared` gives a `keys.Shared(n)`, which no cipher takes: `hkdf` makes a key of it. This breaks programs that used it as a `Key(n)`, or name its type.
- `std.crypto`: `from_pem` of a private key, and the key of `tls.Identity.from`, are the bytes of the file and no `str`, of which nobody can wipe the copies. This breaks programs: write `from_pem(&sys.fs.read(path)?)`, or `&text.bytes()` for a text.
- `hmac`, `hkdf`, `Blake2b.keyed` and `blake3.derive` take their key as a `Secret`, a `Key(n)` or a `Shared(n)`, and `argon2.of` its `secret` as an `Option` of a `Secret`, so that key and message cannot change places. An empty key of HMAC is a panic. This breaks programs: write `&Secret.from(bytes)` for `&bytes`, and `&key` for `key.reveal()`.
- `std.crypto`: `from_der` and `from_pem` of a key say why they refuse a file with a `keys.Refusal`: `Locked` with a password, `OtherKind`, such as "a public key of Ed25519", or `Unreadable`. `tls.Identity.from` says it with a `tls.Mismatch`. This breaks programs that take the `Option`: add `.ok()`, or match `Ok` and `Err`.
- `check --list` and `check --fix` refuse each other.
- Conditions that capture nothing are asked once for all tasks that wait with the same one.
- A queue between two tasks sleeps less often: on ARM an item takes about half as long.
- The warning about a value that nobody uses says so when that value can be an error.
- A loop over a `net.Listener` ends when it is closed or its task is stopped, without a last `Err` of `Stopped`, as `incoming()` did already. Breaking for code that waited for that item.
- **Breaking:** a generic function that gives out a `T`, or has a `&mut` to one, cannot test whether that `T` is a reference, as in `T is View(str)`: who calls would not know where it points.
- What a call keeps is decided by its signature as it is written ([references](https://github.com/snacc-lang/snacc/blob/main/docs/language/references.md)). `set(key: &K, value: V)` of a map keeps what the value borrows and never the `&` to the key, so these are right now:
  - `m.set("{word}!", word)`, where the values of `m` are views
  - `m.set(i, &xs[i])` in a loop over `i`
  - a map of functions that is filled line by line
- A part of a value that would be put into another part of it is refused with words that say so.
- The guide has a page of everyday things, and several places that the docs left open are said.
- `check --fix` no longer pulls in a library module for a bare name that is not defined: the message still says where one of that name stands.
- The pages of `std.deque` and `std.heap` say what they are for; what each function does is in its doc comment.
- **Breaks programs:** an attribute that nothing reads is refused: one of your own in front of a function, a value or a test, `@testing.Only` on anything but a test, and `@c.Library` on a function with a body.
- `snacc package fetch` fetches every package that it can, and then names all that it could not. It
  stopped at the first.
- Where a type's own module has a function of the name that a block of somebody else adds, the module's
  goes first. Both being seen was refused, and a new method in the library broke packages.
- The pages of `std.bitset` and `std.btree` say what they are for; what each function does is in its doc comment.
- The help of `check` says that it looks for findings too, and `--open`, which only editors use, is not listed.
- `takes` of `snacc package tree` names what a list or a map holds, the rights that fit an interface of the package itself, and what a method takes that the package adds to a type of others.
- Contributing: a function of `std` is shown by its doc comment as well as by a page, and a test of its module counts as its example.
- The pages of `std.lists` and `std.maps` say what they are for; what each function does is in its doc comment.
- The page of `std.strings` says what it is for; what each function does is in its doc comment.
- A call is refused where an argument says one number for a type parameter and the wanted result another, as `x: int = add(a, a)` with two `u8`. It worked with `int`, and `y := add(a, a)` with `u8`. Write `add(int(a), a)` or `int(add(a, a))`. In a later version the argument goes first.
- A side of a `|` that the ones before it cover is refused, as a whole arm already was: `1 | 1`, or `(n, _) | (_, n)` where no condition is asked for each. Leave it out.
- Values that two ways through a loop change stay in their register, also when one of the ways reads the old value. Counting the steps of the 3n + 1 problem takes 22 % fewer instructions.
- `xs[i - 1]`, `xs[i / 2]` and an index that only goes down, as in an insertion sort, are not checked when `i` is known to be inside. What can be outside still stops the program.
- A function with a loop or a `match` is written out where it is called, when that is its only call. Methods count too, when no other type of the program has the name. A hash table written by hand takes 40 % fewer instructions.
- `{ x == 3 => 1, 0 }` and a small function given to `count` no longer keep a loop over bytes from running on lanes.
- The pages of `std.fs`, `std.time` and `std.date` say what each is for and its rules; what each function does is in its doc comment.
- The page of `std.process` says what it is for and its rules; what each function does is in its doc comment.
- The pages of `std.net` and `std.http` say what each is for and its rules; what each function does is in its doc comment.
- The pages of `std.tasks`, `std.cli` and `std.regex` say what each is for and its rules; what each function and attribute does is in its doc comment.
- The pages of `std.crypto.tls`, `std.quic` and that of forms, cookies and WebSocket say what each is for and its rules; what each function does is in its doc comment.
- The pages of `std.io`, `std.encoding.json` and `std.big` say what each is for and its rules; what each function does is in its doc comment.
- **Breaks programs:** an `any` is never copied unless its interface asks for `copy: (&self) -> Self`. Put it in an `Rc` where several own it, or add that line to the interface. The same goes for what holds one: an `http.Response` and an `http.Body` can no longer be copied.
- **Breaks programs:** an `any` whose interface asks for `copy` takes only types that have a `copy`, so none with a `drop`.
- **Breaks programs:** `T is Area` is `False` for `T = any Area`, unless `Area` asks for `copy`: what has a `drop` behind it is never recognized.
- **Breaks programs:** a `copy` that takes nothing is `(&self) -> Self` in every interface (`copy.function.shape`). One that takes something, as in `fs.Writer`, is a function like any other.
- **Breaks programs:** a type that claims `Dropped`, or is given for a `T: Dropped`, needs a `drop` of its own. An `any` that is not copied passes, and `T.drops` says the same.
- **Breaks programs:** `raw.address` of a `&` to an `any` that somebody else made is refused (`raw.address.lost`): it gave the address of a copy. The name, field or item that holds the `any` still has one.
- The docs have a page for `any`, with an example for each thing that is refused around copying one, and what to write instead.
- `snacc doc` shows a type whose methods are those of one further up as one line, so `snacc doc core` no longer lists the same block for each number type. `--json` and `--html` have all of it.
- The pages of the language start with values, types, control and functions, and the grammar comes last. A type's own `==` and `hash` have a page of their own.
- The guide no longer counts words, which the tour does, and the pages of the design give reasons without history.
- What a call may keep and how long a borrow lasts have a page of their own, and the page on references is shorter.
- A function that takes its type apart with a test and passes on something larger than before, on any way back to itself, is refused where it stands. It was found only when somebody called it with such a type, after 1024 copies.
- A `.` at the end of a line, and a value that stands on the line below `x :=`, are named in the messages they lead to.
- **Breaks programs:** A `push` to a `Queue` that fails gives the item back: its error is `tasks.Refused(item, why)` instead of an `io.Error`, and so is that of `Shared.when_with`. For the old error write `.map_err((it) { it.why })`.
- `std.http`: a server of HTTP/3 grows with the cores. On Linux it reads from a socket for each core (16 at most), and who finds a request answers it. With eight cores of a Neoverse it gives 162,000 answers a second, not 44,000.
- A field can move out of a name: after `names := c.names` the other fields of `c` are still there, and `c` is whole again once `c.names` has a new value. A type with a `drop` still needs all of its fields: [references](https://github.com/snacc-lang/snacc/blob/main/docs/language/references.md#what-copies-and-what-moves).
- A tuple or a record that is written out knows which field borrows what: after `p := P(&xs, &ys)`, `p.b` can still be read when `xs` changes.
- `snacc test` no longer stops a test after 60 seconds by the clock, which failed on busy machines: it stops one that used a minute of CPU time, or that waited for a minute without computing. `--timeout TIME` is by the clock, as before. A test that waits for more than a minute needs it.
- A copy of a tuple or a record, and a pattern that takes a name apart, know which field borrows what: after `P(_, b) := p`, `b` can still be read when what `p.a` borrowed changes.
- `std.http`: a server of HTTP/2 takes another task for a connection only when its handler waits or a core is free. Under load it needs 4 MB, not 27, on one core of a Neoverse, and about 30, not 385, on eight.
- **Names of the library, which breaks programs.** An old name is refused with the new one, and `snacc check --fix` writes it, until 0.3:
  | Before | Now |
  |---|---|
  | `push` of `maps.Set`, `btree.TreeSet`, `bitset.BitSet` | `add`, and `add_new` says whether the item was new |
  | `list.find(fits)`, `find_last(fits)`, `count(fits)` | `find_by`, `find_last_by`, `count_by`; `find(&item)` looks for an equal one |
  | `Map.value(at)` | `Map.at(place)` |
  | `Heap.peek()`, `pop()`, `swap(item)` | `first()`, `pop_first()`, `push_pop(item)` |
  | `lru.Cache.order()` | `keys()` |
  | `Rc.swap(value)` | `replace` |
  | `big.Int.new(n)`, `big.Int.from_u64(n)` | `big.Int.from(n)`, for every type of integer |
  | `date.parse`, `date.from_unix` | `date.Date.parse`, `date.Date.from_unix` |
  | `layouts.Layout.new(pattern)` | `layouts.Layout.from(pattern)` |
- These need a look at the program, so the refusal says what to write and `--fix` leaves them: `time.brief(n)` is `layout.duration(n)`, `big.Rat.new(a, b)` is `big.Rat.from(&a, &b)` of two `big.Int`, `lists.flatten` is an `extend` in a loop. `str.snake()` and `str.camel()` are gone.
- `keys()` and `values()` of a `btree.TreeMap` lend, as those of a `Map` do. `.list()` behind them copies.
- `cli.Size` reads `K`, `M`, `G` and `T` as powers of 1000, and `Ki`, `Mi`, `Gi` and `Ti` as powers of 1024, as everybody else does. `10M` was 10,485,760 bytes and is 10,000,000.
- The variants `Boolean` and `Table` of `toml.Value` are `Bool` and `Object`, as in `json.Value`.
- `snacc check --json` gives every error and not the first ten, so that `--fix` and editors see all of them at once.
- `check` also finds `if x < 0 { continue }` in a loop, which the arm `x < 0 => continue` says, and `--fix` writes it.

### Fixed
- On macOS a program whose time is up takes with it what it was just starting. Now and then such a one went on.
- The layout of some C records: on Windows `@c.Packed` no longer undoes the `@c.Align` of a member, and on a Mac with Apple silicon a bit field of no width no longer aligns the whole record.
- `snacc bindings` keeps the widths of bit fields in a union, and writes unions that only an array of `f64` covers.
- A constant in a function of a module that is listed as `small` no longer switches that off for the rest of the function.
- On Linux a program that is itself limited in memory can start another one with a higher limit, which then gets its own.
- Three optimizations gave wrong programs: bytes put together from `i8`, `i16` or `i32` items took the next item for the sign, a limit compared without a sign could let a loop read behind a list, and a loop with a sum of sums as its index ended the compiler.
- `Host.connect` no longer spends all of its time on an address that is silent: after 250 ms the next one is tried beside it, IPv4 and IPv6 in turn, and the first that answers wins (RFC 8305). When none works, the error is that of the first address and no longer that of the last.
- A client over HTTP/3 leaves each address of a host a share of the time to connect.
- A timeout of `int.max()` no longer panics with an integer overflow over HTTP/3, through a proxy, at a server, in a topic, at a closing WebSocket or in a DNS lookup.
- A program at a terminal of its own (`Program.terminal`) starts with no signal ignored or held back, so Ctrl-C reaches it even when the program that starts it ignores signals, on Linux and macOS.
- A function with a `&fs.Reader` could write, when the directory stood in another type, a list, a function or an `any`.
- **Three ways to read freed memory without `raw` are refused.** This can refuse a program that was accepted:
  - `push` of a `Deque`, `insert` of a list and methods of your own keep a function that is written in the call, when `self` has a list for functions of that type. What it reads has to live as long, and can't change meanwhile.
  - After a call with `&mut s.a` and `&mut s.b`, one field may point into the other, as with two names.
  - A value that borrows from itself can't be lent whole with `&mut`, since `pop` and `replace` move it.
- `layout.bar` no longer panics on numbers so large that their product with the width does not fit an `int`.
- `big.Decimal.parse` and `big.Rat.parse` read an exponent with a `+`, as in `1e+5`.
- TOML takes a comment right behind a date whatever it says, as in `day = 1979-05-27 #a: why`.
- `trimmed` and the hash of a `big.Decimal` with many zeros at its end take few divisions, not one for each zero.
- `nearest` of long strings and `layout.wrap` of long lines take as long as the text, not the square of it.
- A date layout with two of `%millisecond`, `%microsecond` and `%nanosecond` refuses a text where they differ.
- `replace` and `replace_by` of a regular expression panic for a `most` below 0. They replaced nothing.
- Dividing a large `big.Int` that comes out even no longer panics, as in printing a power of ten with thousands of digits.
- `snacc lsp` keeps what it knows when you open or close a file of the program, and while you type it finishes the check that runs instead of starting over with each key.
- Two ways to read freed memory that the checker let pass: a name that had moved counted as given a new value when only the test of a match arm did that, in `Some(x) and { xs = [x], x > 1 }`, or only a `for` over the fields of a variant that has none.
- `std.http`: a client that says over HTTP/2 that it begins nothing more still gets its answers, such as Node with `close()`.
- `std.http`: a client waits over HTTP/2 as long as its `Timeouts` say for a server that reads nothing, and not for 30 s or 60 s.
- `std.http`: a cookie with a date that does not exist, like 31 February, stays until the client ends, as in browsers.
- `std.markdown`: links to a long definition no longer make a page thousands of times as large as its text.
- `std.html`: an address of `data:image/` with a tab or a line end in its kind can no longer be SVG, which holds code. Only kinds of pictures that hold none are allowed.
- `std.html`: a link to `#%C3%A7a` finds the id `ça`, and a `src` of `#name` needs no element.
- `std.archive.zip`: a member whose method, sizes or sum differ between its header and the list is `Corrupt`.
- `std.archive.tar`: a pax header for all members that follow counts.
- A name whose IPv6 address never comes no longer holds up `Host.connect` on Linux: both are asked for at once, and once there is an IPv4 address the other has 50 ms left (RFC 8305).
- Connecting to a host with several addresses no longer calls one connected that is still waiting, once another has failed. On Windows, where a refusal takes two seconds, a refused connection looked like a good one.
- A block of arms or a match of whole literals gave a wrong float where one was wanted, as in `1.5 + { hit => 1, 0 }`.
- `%`, `+%`, `-%` and `*%` between literals are refused where a float is wanted. `x: f64 = 7 % 2` was 0.0. `f64(7 % 2)` is refused too.
- `snacc package add` and `update` pass over a release that cannot be taken, say why, and try the one before it: a tag that does not match `version`, a newer snacc, or a dependency that breaks what else you use.
- `update` brings the other packages up to date when one of them cannot be, and `update --check` shows what `update` does.
- A dependency that only one package uses moves with that package, also to a version that breaks.
- A limit set to 1, 2 or 3 is that number. It was read as a level: `--set limits.parameters=1` reported nothing, and `=2` only noted it. A check that sets such a limit can now fail.
- `json.stream` holds documents to `most`, also short ones that came in one read.
- `tar` refuses a name or link target with a zero byte, which it cut short before. Writing one panics.
- `watch` and `track` see writes to a file that stays open, such as a log.
- `unicode.caseless` is right for ranges that are not in order.
- A second `lock` on a `File` gives up the first one, also when it fails: this is now said.
- Sentences of the docs and doc comments that were not true.
- `suspect.secret` also finds a secret that got a name or was copied before it is compared, one in a text or as hex, and the code of an HMAC that is compared as text or bytes: `"sha256={hmac.of(..)}" == header`.
- `snacc package add` and `update` no longer leave packages that use each other in a circle, which nothing builds with: a release that closes one is passed over, and your own name counts.
- `check --fix` no longer moves where a `drop` runs, takes away the parentheses of `(-5).str()`, writes an `extend` with other items, moves a `mut` into the line above, or escapes the `{` of an unfinished interpolation.
- `check --fix` says "fixed" once the file is written.
- A change of `self` is answered with `&mut self`, not with a copy that loses it.
- Adding up an `i32` list into an `int` gave a wrong number on x86-64, from four items on.
- A constant of a type with `drop` was taken when its parts were numbers, as in `held := Lock(3)`. It is refused like every other one.
- The time to build a program doubled with each tuple that held another one twice, where the types were inferred: 22 levels took 21 s and take 0.3 s.
- `swizzle` with places that are known before the program runs took `min` and `saturating_add` of signed lanes for ones without a sign.
- WebAssembly: `numbers.rotate_left` and `rotate_right` of a `u32` doubled the code of everything before them, so a cipher could become too large to start.
- WebAssembly: a full stack always says `stack overflow`, also in a function with a large frame.
- On ARM, `--target x86_64-linux --level v3` stopped the compiler when a constant took many steps to work out.
- `std.crypto`: `from_der` of a key refuses a file with more bytes behind it that begin like a further field. It took some of them.
- `@Omitted` leaves out fields with names only. A variant such as `Two(Option(int), int)` lost a `None` in front, and what was written could not be read back.
- On Linux, `stop` also reaches what becomes another program after it was asked, as a command that a shell was just starting. It could run on, and `stop` with it, until the time for grace was over.
- On macOS too, a `lock` that fails leaves the `File` with no lock. It kept the shared one there.
- `doc --guide` names a start page that is not there, `run` and `test` say when a program is built for a machine that cannot run it, and `profile cpu --stack` above 64 is refused instead of cut.
- `std.http`: a client over HTTP/2 no longer waits twice, for its answer and then to say that it wants none, when the server reads nothing.
- `std.html`: a forbidden scheme is `BadAddress` also in `background`, `manifest`, `codebase`, `longdesc`, `lowsrc` and `dynsrc`, in each URL of `srcset`, `imagesrcset` and `ping`, in `to`, `from`, `by` and `values` of `<set>` and `<animate>`, and in the URL of a `<meta http-equiv="refresh">`.
- `std.quic`: a server told a client a new name of the connection before it knew that name itself. Under load a client that used it at once got a stateless reset, which ended the connection with all its requests.
- `std.compress`: a `Decoder` of deflate, zlib or gzip copied 32 KB for each piece that came. Input in pieces of a few bytes is unpacked ten times as fast.
- Renaming a method of an interface renames those that fit it with it, and the other way round.
- Formatting in an editor keeps the line ends of a file with `\r\n`.
- `check --fix` no longer writes `numbers.max(a, b)` or `numbers.min(a, b)` where a value of the function is called `numbers`.
- `K := Keep` has the parameters of `Keep` when that is a name with parameters itself: `K(int)` was refused.
- Five messages that sent people the wrong way: a value behind an arm in a loop, a `&` in front of a value that a function takes, `put(&note.id, note)`, a list of what a loop lends, and a `?` in a closure.
- `std.archive`: `archive.unpack` counts all that it makes against `most`: names, link targets and the directories on the way to a member as well. 184 bytes could make 20,000 directories. A directory keeps its mode, where a private one became readable by all. On Windows, names that it cannot open again, like `NUL`, `a.` and `a:b`, are `archive.Unsafe`.
- `std.fs`: `remove_all`, and the end of a `temp_dir`, remove a tree that is deeper than the program may open files. It gave `io.TooManyOpen` and left the tree there.
- `ecdh` wipes the y of the shared point too, from which its x follows but for three guesses.
- A full disk no longer panics `--help` of a program that uses `std.cli`.
- `doc` keeps a code example out of the list of modules.
- Clearer messages: a wrong check name in `package.sn`, `use a/b`, `package add` of a directory without git, `debug time --against` something that is no snacc, and `drop` is no longer offered among what can be called.
- Completion and the help for a call work again in an editor while `package.sn` is broken on the disk and its repaired text is open and not saved.
- `snacc query names` says so when the place that it is asked about is not in the file, also in a program with a mistake, and no longer checks the program first.
- A program with tasks gives the memory of a burst back to the system also when most of it was in pieces of a few sizes. Before, all of that stayed.
- After `sys.tasks.trim_after(None)` a later `trim_after(Some(time))` works again. Before, one waiting task could switch it off for good.
- The examples whose tasks wait for each other use `together`. With `over` they could wait for ever when the system gave fewer threads.
- A `timeout` of `when`, `acquire`, `push` or `pop` also counts while another task has the value. Before, the wait for the turn had no end.
- A very long `timeout`, such as `int.max()`, no longer panics.
- After `fork`, using a shared value that another task was changing at that moment panics. Before, the copy waited for ever.
- On a busy machine the last of 2,000 tasks whose time is over was up to 2 seconds late, and is now some 50 ms late.
- What a worker of a `Pool` pushes before its first `next` is seen by the others. Before, they could think that all work was done.
- On Linux a short name of a host is completed by `search` and `ndots` of `/etc/resolv.conf`, as glibc does it. It was asked for as written and not found.
- `Child.stop(grace)` in a task that is stopped kills at once. Before, the task waited for all of `grace`.
- On Linux, `stop` no longer waits twice as long as `grace` for a program that is just starting another one.
- Ctrl-C while an entry of `repl` runs ends the entry, not the prompt and its session.
- A server without files left waits before it tries to take the next connection: 1 ms, then twice as long each time, up to a second. Before, it used a whole core for that.
- An error about a missing interface names a type such as `str` or `Secret` as a way out only when its `from` takes the value and gives what is asked for.
- A release whose `package.sn` is refused is passed over and said, like any other that cannot be
  taken. It ended `add` and `update`, also when it was a newer one that nobody asked for.
- A QUIC client does not follow a server out in the world to a `preferred` address in a private network.
- A copy of what a call or a part only points at keeps the references in it: after `q := same(&p)`, where `p` holds `&xs`, `xs` could change or go while `q` still pointed into it.
- On Windows, Ctrl-C reaches a program at a terminal that `std.process` opens for it, also when the program that starts it ignores Ctrl-C.
- The help for `b += -1` with a `u8` is `b = u8(b + -1)`, and no longer `u8(b += -1)`, which is no program. A pattern of another type is no longer offered a conversion.
- A function that takes the length `k` out of its type parameter and calls itself with a longer array is refused where it stands, and no longer only once somebody calls it with an array.
- `size(bytes.view(0, 1))`, where `size` takes a `&List(u8)`, is right inside of a generic function that is used with a type that has a `drop`, as it was in any other. So is `size(&bytes.view(0, 1))` with the `&` written, which was refused everywhere.
- A rename from a use site reaches the other packages of the program, such as the `pub name := ..` of a directory package.
- A rename is refused where a `.sn` file of the directory that the program does not reach may use the name, which it would leave broken.
- Names and completion in a file of many definitions take time in line with its length: with 8000 functions in a row, completion takes 0.05 s and not 5.
- `snacc lsp` refuses a request with the reason when the compiler did not answer it, as when it ran out of time or memory. It said `null`, which an editor shows as nothing being there.
- `snacc package add` and `update` stop with the reason where an address does not give the newest
  release. What it takes back was passed by in silence, and a later refusal was reported as if it
  were that of the address.
- `snacc doc --html --guide` reads pages only from below the current directory or that of the first
  page. A link or a symlink in a package put any Markdown file of the machine into the website.
- `snacc package add ADDRESS --at COMMIT` takes a commit only if a branch or a tag of the address leads
  to it. A server can give out commits of a fork under the address of the package.
- Files below a directory can be opened on a Linux that does not know `openat2` (before 5.6), and in a container whose filter forbids it. The path is then followed name by name, and still cannot lead out.
- Programs can be started on a Linux without `close_range` (before 5.11) or behind a filter that forbids it. What is open is then read from `/proc`, and without that it is `io.Unsupported`.
- Freed memory was read by `f(&b, set(&mut b))` where the first parameter is a `&any` or a `View`, also in records, tuples, lists and the list of a `for`. Now `&b` is read when all the values are there.
- Freed memory was read through a `&any` made by a function that no other file sees, or of a type that fits by a file that is not imported: it kept no borrow.
- `any.copy(..)` with something in it, as `w.copy(from, to)` of a `&any fs.Writer`, called the `drop` of the value.
- Freed memory was read through `(&h, { h = .. })`: a tuple and a list kept what `h` borrowed before the later value changed it. A call was right.
- Freed memory was read by `f(&h, { h = .., y = .. })` where the new `h` borrows `y`, in calls, records, tuples and lists. That is refused.
- A list that is left while it is filled, as `[1 + k?]`, never gave its memory back.
- On Windows a release whose `package.sn` is refused is passed over too. It ended the command, since
  the file was read first by a copy of the process, which Windows does not have.
- The help for two numbers of which neither type holds the other does what was meant: `int(a) + b` for a `u32` and an `i32`, and no longer `a + u32(b)`, which panics below 0. Where no type holds both, it says what the conversion does: `panics below 0`, `panics above ..` or `rounds large ones`.
- A pattern with a `|` in many parts and a condition is written out once for each way, and no longer once for each combination of them: 20 parts took more memory than there is.
- `check --fix` checks what it wrote before it saves it: a fix that would leave more errors is not written, and named.
- `package new` leaves no half directory behind when a file cannot be written.
- Ctrl-C in `test` takes the progress bar away, and what it killed is not reported as a failed test.
- `std.fs`: on macOS, and on a Linux without `openat2`, to write a file at a path that leads out of the directory and ends in `/` is `Outside` again, and no longer `IsDir`.
- On Linux, stopping a program no longer leaves behind one that a shell was just starting.
- `format` of a link to a file replaces that file as a whole, so a full disk or a kill no longer cuts it. The link stays.
- `check` says which directory beside the program it could not read, and checks the rest.
- `test` stopped by Ctrl-C says which tests were running.
- On macOS, several threads or programs that open the same new file through a `Dir` at once no longer get `NotFound`.
- `snacc check --fix` repairs every file of a package. In one without a program it judged the new text beside the old one, said "it would leave more errors" and changed nothing.
- An editor sees what is not saved yet in every file of such a package, and not the file on disk as well.
- An editor suggests modules in one order, those of the program first, and of two with the same last name always the same one. It went by which file was read first.

## 0.1.0-alpha.1, 2027-01-01
The first version. It is an alpha: a program that works today may need changes for the next one, so note the version you use.

### Language
- Values with one owner, `&` and `&mut` without lifetimes in signatures, and a borrow that ends where it is last needed. A value that borrows from itself stays where it is: [references](https://github.com/snacc-lang/snacc/blob/main/docs/language/references.md).
- `a..b` and `a..=b` are values of the type `Range`, with `len`, `has`, `rev` and `step_by`: [ranges](https://github.com/snacc-lang/snacc/blob/main/docs/language/values.md#ranges).
- `Option`, `Result` and `?`, and a panic for an overflow, a bad index and other mistakes: [errors](https://github.com/snacc-lang/snacc/blob/main/docs/language/errors.md).
- Records, variants, and matches that have to cover every case, with ranges and `..` in patterns: [types](https://github.com/snacc-lang/snacc/blob/main/docs/language/types.md), [control](https://github.com/snacc-lang/snacc/blob/main/docs/language/control.md).
- Generic functions and types with bounds, also over numbers, with sums such as `Array(int, w * h)`: [generics](https://github.com/snacc-lang/snacc/blob/main/docs/language/generics.md).
- `@` runs ordinary code while compiling, and reflection goes through the fields of a type: [compile](https://github.com/snacc-lang/snacc/blob/main/docs/language/compile.md), [reflection](https://github.com/snacc-lang/snacc/blob/main/docs/language/reflection.md).
- Only `main` gets the outside world, and passes parts of it on: [system](https://github.com/snacc-lang/snacc/blob/main/docs/language/system.md).
- Definitions are private to their file. `pub` shows them, and `pub(parser)` shows them to one module: [modules](https://github.com/snacc-lang/snacc/blob/main/docs/language/modules.md).
- `Simd(T, n)` for many numbers at once, and functions that are compiled for each level of the CPU: [lanes](https://github.com/snacc-lang/snacc/blob/main/docs/language/lanes.md).
- The compiler works on neighbouring fields and items as two lanes where both get the same arithmetic, with the same result to the bit.
- `View(str)` and `View(List(T))` are a piece of a text or a list without a copy, and what `split`, `words` and `trim` give: [views](https://github.com/snacc-lang/snacc/blob/main/docs/language/views.md).

### Commands
- One executable with the compiler, the library and all tools. It compiles itself from its own sources.
- `run`, `build`, `test`, `check`, `format`, `repl`, `eval`, `explain` and `doc`, and `--watch` for some of them, which checks only what changed: [commands](https://github.com/snacc-lang/snacc/blob/main/docs/tools/commands.md). At a terminal a build names the stage that works, and shells complete the names of tests and functions.
- `package` creates and checks packages, and adds and updates those of others by address, version and hash. A release is a tag, and what breaks is never taken by itself: [packages](https://github.com/snacc-lang/snacc/blob/main/docs/tools/packages.md).
- A refusal of what other languages write, or of a name spelled almost right, says what to write instead. So do whole lines such as `let x = 1`, `x => x * 2`, `User { name: "a" }` or a template string, and habits such as `loop`, `Some(n) if ..` or `?` onto another error. A command line that lacks something is shown its usage, or the commands to choose from.
- A refusal of a name that is taken, a function that outlives what it reads, a missing `==` of a bound, or a call such as `n.abs()` or `m.get(key, 0)` says what to write.
- `check` finds more than errors, in seven layers with a level each, takes checks of your own, and writes most fixes with `--fix`: [checks](https://github.com/snacc-lang/snacc/blob/main/docs/tools/checks.md).
- `test` has coverage, filters, shards, repeats, expected texts in files that `--accept` writes, tests for some systems, and reports as JSON and JUnit. A failure says where two large values differ, and which round of a loop it is: [testing](https://github.com/snacc-lang/snacc/blob/main/docs/tools/testing.md).
- `test --fuzz TIME` searches for values that a `testing.counterexample` does not hold for, guided by which code they reach: [fuzzing](https://github.com/snacc-lang/snacc/blob/main/docs/tools/fuzzing.md).
- A generic function whose machine code is the same for two types stands once in the program.
- No memory is taken for a number inside a string, a slice that is only compared, a list written at a `for`, or a `replace` that finds nothing.
- `profile` shows time, memory and size, with flame graphs and a timeline. `bench` compares with the last run: [bench](https://github.com/snacc-lang/snacc/blob/main/docs/tools/bench.md).
- `build --debug` for `gdb`, `lldb` and `perf`, which find the sources from any directory: [debugging](https://github.com/snacc-lang/snacc/blob/main/docs/tools/debugging.md). `--guard` finds memory that `raw` or C uses wrongly: [raw](https://github.com/snacc-lang/snacc/blob/main/docs/language/raw.md#--guard).
- `lsp` gives editors errors, completion (also of fields in a call, of keywords and of modules that are not used yet, as in `maps.`), renames, hovers and fixes, and keeps colors and outline while you type. After a change it checks only the bodies that changed, except on Windows: [editors](https://github.com/snacc-lang/snacc/blob/main/docs/tools/editors.md).
- `util bindings` writes the declarations of a C header: [bindings](https://github.com/snacc-lang/snacc/blob/main/docs/tools/bindings.md).
- `doc --html` makes a website of a package or the library, with a search. `doc --all --json` lists every name with its kind, file and line, to make your own.

### Library
[The library](https://github.com/snacc-lang/snacc/blob/main/docs/library/README.md) lists every module. In short:
- **Text**: strings, Unicode, regular expressions in linear time, HTML, Markdown, dates by a pattern.
- **Data**: JSON, TOML, CSV, `.env`, binary with integers of 1 to 8 bytes, hex, Base32, Base64 and UTF-16, and what a format of your own needs. A type of yours that is one text is marked once, for all of them. Gzip, zlib, deflate and Zstandard, whole or in pieces, tar and zip, checksums, UUIDs, versions. What reads a format of text says in a `Result` where it is wrong.
- **Collections**: maps and sets that keep their order, ordered maps, heaps, queues, bit sets, LRU caches, sorting. Methods of one name do the same on each, `retain` among them. A map changes a value where it is (`change`), and makes one only when its key is missing (`entry_with`).
- **Numbers**: floats with the same bits everywhere, integers and decimals of any size, statistics.
- **Files and processes**: directories that nothing leads out of, atomic writes, the times of files, locks, what changes in a whole tree, open files that a test keeps in memory, globs, other programs, also at a terminal of their own that changes no byte, copies of the running one, signals. A write to a program or a connection can end in time and says how much went, and your terminal can be handed over to either.
- **Terminal**: command lines read into a type, with dates, networks, UUIDs and versions among its values, and completion for shells, prompts, progress bars, tables, colors, logs.
- **Concurrency**: `std.parallel` for all cores, `sys.tasks` for work that waits, with queues, pools and shared values. Thousands of tasks take little more memory than they touch.
- **Network**: TCP, UDP and Unix sockets, HTTP/1.1, HTTP/2 and [HTTP/3](https://github.com/snacc-lang/snacc/blob/main/docs/library/network/http3.md) with routes whose handlers share a state, forms, cookies and WebSocket, TLS 1.3, and QUIC, which is not settled and whose connections follow an address that changes, use longer datagrams where the way takes them, and hear marks of full routers. [`std.net.dns`](https://github.com/snacc-lang/snacc/blob/main/docs/library/network/dns.md) asks for any record of a name, such as mail servers and texts.
- **Testing**: `testing.pipe` and `testing.listener` are connections in memory, for servers and clients without a port. `http.Error.status()` is the status that answers a body nobody could read.
- **Cryptography**: SHA-2, SHA-3, BLAKE2b, BLAKE3, HMAC, HKDF, Argon2id, ChaCha20-Poly1305, AES-GCM and AES-GCM-SIV, X25519, Ed25519, their relatives on the curves of NIST and 448, RSA, ML-KEM, X-Wing, ML-DSA, SLH-DSA, HPKE. Every key is read and written as DER and PEM in one way, and RSA keys from 1024 bits on can be used to check old signatures. Nobody outside of the project has audited it.
- **C**: functions, callbacks and records of C libraries: [C](https://github.com/snacc-lang/snacc/blob/main/docs/library/system/c.md).

### Packages
- [`lsp`](https://github.com/snacc-lang/snacc/blob/main/packages/lsp/README.md) is for writing a language server: framing, messages, positions in UTF-8, 16 and 32, `file:` URIs and the records of LSP 3.17. `snacc lsp` is built on it, and [examples/large/ini](https://github.com/snacc-lang/snacc/blob/main/examples/large/ini) is a small server.
- [`object`](https://github.com/snacc-lang/snacc/blob/main/packages/object/README.md) writes executable files for Linux, Windows (x86-64 and ARM64) and macOS from machine code, as the compiler does: ELF, PE and Mach-O with its signature.

### Systems
- The compiler runs on Linux, Windows and macOS, on x86-64, and on 64-bit ARM for Linux and macOS. It makes programs for all of them from any of them.
- `--target wasm32-wasi` makes a WebAssembly module, which Wasmtime and other runtimes of WASI run. It has no threads and no network: [WebAssembly](https://github.com/snacc-lang/snacc/blob/main/docs/tools/wasm.md).
- Programs without an operating system for `x86_64-none` and `aarch64-none`: `main` gets the machine, interrupts arrive while a program waits, `devices.dma` is memory that a device uses by itself, a panic shows the calls that led to it, and `raw.emit` runs single instructions: [bare machines](https://github.com/snacc-lang/snacc/blob/main/docs/guide/bare.md).
- Extensions for [VS Code](https://github.com/snacc-lang/vscode-snacc) and [Zed](https://github.com/snacc-lang/zed-snacc), and editor files for Neovim, Helix and what reads TextMate or Chroma grammars.
- `examples/` has nine small programs of one file, a shell for a bare machine, and nine large programs: a search tool, a file server, a language server, a viewer for what fills a disk, a key-value server that speaks the protocol of Redis, most of `jq`, a JSON API, a site with sessions and an upload service.

### Known gaps
- An Intel Mac was never tried. The suite for it runs with Rosetta.
