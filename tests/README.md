# The suite

`snacc run tests` runs everything that has to hold before a change lands, from the root of the repository. The compiler that runs it should be one that is known to work; `--snacc FILE` says which one is judged, `bin/snacc` when it is left out.

| Command | Judges |
|---|---|
| `snacc run tests matches` | only what has that word in its name |
| `snacc run tests --accept` | everything, and takes what refusals say now into `cases/said.txt` |
| `snacc run tests --failed` | what failed last time |
| `snacc run tests --list` | nothing, and lists the names |
| `snacc run tests --slowest 10` | everything, and shows what took longest |
| `snacc run tests --shard 2/4` | the second of four shards, for machines that divide a run |
| `snacc run tests --within 25` | everything, and fails two minutes before 25 are over with a list of what still runs |
| `snacc run tests --all` | everything, and fails where this machine lacks what a check needs |
| `snacc run tests --json` | everything, with a line of JSON for each failure |
| `snacc run tests --level v3` | everything, with every program built for that CPU level |

Programs run with [`--guard`](../docs/language/raw.md#--guard), which also puts rubbish into each bit of a register that [nobody defined](../docs/contributing/values.md#the-guard). One that is written by hand is made twice, as always and with `--no-inline`. Of those that the suite makes itself, every other one is made with `--no-inline`. The compiler checks its own middle form while it does that (`--verify`). So a leak, a wrong free and a use after free are all found, in every case. Cases that only ask questions share a program with up to 40 others, one module each (`harness/together.sn`). When something is wrong in it, each is made by itself, and says what. It judges as many at once as there are cores, or `--jobs N` (`harness/jobs.sn`), and shows each failure when it is found (`harness/report.sn`). A check that builds programs as large as the compiler takes more than one of these seats where there are many (`harness/seats.sn`), so that the suite stays in little memory. A program gets 1 GB. It hangs when it takes more CPU time than 20 builds of the compiler, or says nothing and uses none for a minute (`harness/clock.sn`), and not when the machine is busy. A run gives up after 100 failures.

`bin/run/times` keeps how long each job took, and the next run starts the longest first. A job fails that takes more CPU time than 100 builds of the compiler (`harness/budget.sn`), or than its `builds` in `whole/whole.sn`.

A failure says how long it ran, its CPU time and how busy the machine was (`harness/machine.sn`). When at most five jobs failed, each is judged again, up to 20 times alone and then 20 times beside itself (`harness/again.sn`). That tells what is broken from what fails by chance, and the run has failed in either case: what fails by chance is a mistake too. A check works in an empty directory below `bin/run/`, `by.top`. It goes when the check holds, and stays for a day when it does not, so two runs in one tree do not meet (`harness/place.sn`).

- `cases/*.test` are written by hand, one file per part of the spec. `misses.test` holds what broken compilers showed that nobody was watching.
- `commands/*.txt` is what somebody types and what it answers, [as text](#commands).
- `random/borrows/` writes programs at random about what borrows, moves and `drop`, and `borrows.sn` runs those that the checker accepts: one that does not come to its end read what was freed, and is printed as small as it gets. The suite tries the same few hundred, and `--hunt SECONDS --seed N` goes on for as long as one wants.
- `random/families/` makes the cases that are too many to write. A family works out every answer itself and never asks the compiler that is judged.
- `whole/` has checks that no single case shows, like the compiler compiling itself.
- `random/edits/` changes real programs at random, one step after the other, and `edits.sn` asks a check that stays and one from the start what is wrong after each: both have to say the same. After a step it also asks the check that stays for names, offers and signatures at places taken at random, which have to be what `snacc query` says from nothing. What differs is printed with the fewest changes that show it. The suite tries the first 48 seeds, and `--edit SECONDS --seed N` goes on, with the compiler among the programs. `crashes.sn` breaks the files of cases and examples by their words, bytes and size, and asks the commands and `snacc lsp`: none may stop, hang or answer differently the second time. The suite tries 48 seeds, and `--crash SECONDS --seed N` goes on.
- `random/smith/` writes whole programs at random, and `smith.sn` builds each in several ways that all have to say the same: while compiling and at run time, with `inline` 0, default and 500, with `--debug` and on x86-64 v3. Narrow numbers and plain records are also compared with what comes back from a list and from `lists.Packed`. `smith/shapes/` adds what optimizers get wrong: large records passed and given back, places that may be the same one, exits inside of loops, strings and slices, and a panic after so many steps that a value takes the compiler's longer way. The first one that differs, is refused or ends wrongly is printed as a case for `cases/`, made as small as it gets, with its seed. A panic while compiling has to say the same words at run time. `random/known/` adds programs that come with their answer, worked out while they are written: loops whose limits and places stand at the ends of a type, words put together from bytes, lanes, and literals with the type that they get from around them. Builds that are all wrong in the same way show there. The suite builds the first 128 with `--verify` only, and 32 of each known kind, and `--smith SECONDS --seed N` goes on. A seed gives the same program on every system, and a run ends with a number made of all the answers, to compare two machines: with `--smith 0` it is one round.
- `random/peers.sn` lets the library read what a peer that means harm can say: heads and frames of QUIC, messages of TLS, all of HTTP/3, and a server that answers our client with it. `std.http.three.hostile` makes the bytes. None may stop the program, be waited for without an end, or mean something else when it comes in other pieces. The suite tries 400 seeds, and `--peers SECONDS --seed N` goes on.
- `random/library/` asks `std` for texts, numbers, dates and collections made at random, and works out each answer a second time in a plain and slow way. The suite tries 1600 seeds, and `--library SECONDS --seed N` goes on.
- `random/broken.sn` tells how good the suite is: it breaks the compiler in one place at a time, a `<` to `<=`, a number one higher, a statement left out, and says which job noticed first, if any. `--broken COUNT --seed N` judges that many changes which build and make another compiler, many side by side in trees below `bin/broken`, and keeps each result in `bin/broken/changes-N.jsonl`, so a run that was ended goes on. `--at FILE:LINE` takes only the changes there, `--against DIR` asks the suite of another tree about the same ones, which shows what a cut would lose, and `--json` prints the records. A changed compiler may take all memory, so everything it builds and runs is held to 16 GB of addresses.
- `harness/judging.sn` makes a compiler for `--smith` and `--hunt` that tries each function before and after its passes, in eight made-up worlds: `compiler/ir/meaning.sn` runs both forms on the same words, memory and answers of calls, and both have to do the same that others can see. When they do not, it goes pass by pass and names the first that changed something. `snacc` itself has none of this.
- `random/chance/` is what both share: the choices that a program is made of, how they are made smaller, and the rounds of a search.
- `vectors/` compares the library with what others say, NIST and Wycheproof among them. The suite runs every file there, and what they compare with is a package of its own: [vectors](https://github.com/snacc-lang/vectors).
- `tls/` drives `std.crypto.tls` with the tests of BoringSSL, by hand: [BoGo](tls/README.md).
- `secrets/` holds tests with a [secret](../docs/tools/secrets.md) for all of `std.crypto`, and `whole/secrets/secrets.sn` has `snacc test --secrets` judge them in several builds. It needs `valgrind`, on Linux. A test that was judged right does not run again in the same program: `secrets/<arch>.txt` has its hash, which `--accept` writes anew. What has to be noticed, `secrets/wrong.sn`, always runs.
- `whole/secrets/leftovers.sn` looks for what is left of a secret in memory that is free again.
- `whole/editor/grammar.sn` needs `tree-sitter` (`cargo binstall tree-sitter-cli`).
- `harness/levels.sn` builds the cases of `lanes.test` for every level that this CPU has, and runs programs on emulated CPUs that lack their level. It needs `qemu-x86_64`.
- `rules/spec.sn` tries every example of the spec and the tour, runs those marked `test`, and compares what a program prints with the `output` below it.
- `rules/rules.sn` has the rules of `docs/contributing/conventions.md` that a program can check, each with a page that breaks it.
- `harness/mended.sn` asks every case written by hand what `snacc check` says to write. All of it together has to leave a right program that does the same.
- `cases/said.txt` holds what each refusal says, word for word.
- Every code in `compiler/check/codes/` must have a case written by hand, or the suite fails.

```
=== what this shows
program
>> expression
= the value it has to equal
>> expression
panics the code it panics with
>> expression
panics the code at std/lists.sn in map, 3:9 in half, lib.sn:7:5 in boom, 2 more
```

The places after `at` are all that the program has to name, the innermost first, up to the question itself. The case's own file goes without its name.

Instead of questions, a case can end with `refused code`, where `// here` marks the line that must be named and `refused code at 9` the column, or with `prints` and what `main` prints. `finds cost.copy` is the same for what one check of `snacc check` says of a program that is right, `finds limits.file 3` with a limit, and `silent cost.copy` says that it finds nothing. Every check has both. `asked debug why f` instead of `prints` hands the program to the compiler with these words, and what follows is what it says, without the lines about `core`. `exits n` sets the exit code to expect, and `given one two` what follows the name of the program. `threads` before the questions or `prints` says that the program starts some: it gets 1 GB more for each core, and is wrong when none starts. `unguarded` is for a case that measures its own memory, since `--guard` keeps what was given back, or that asks for it a million times, which `--guard` makes slow. The library that such programs and the tests of `std` get lets threads give up their memory at nearly every wait, not after seconds (`harness/sources.sn`). `on linux`, or `on linux macos`, keeps a case for these systems, when it is about something that the others lack. `--- path.sn` starts another file; what stands before it is `main`. A case can also end with `tests`, or `tests "part"` for the tests whose name holds that, and then what the program of its tests prints; `exits 1` stands before it when one fails.

## Commands
Each file of `commands/` is a directory of its own, in which its steps go in turn (`harness/script.sn`). What belongs to a file or an answer is indented by four spaces:

```
// A comment says why.
--- a.sn
    main := (sys: System) { sys.stdout.print("hi") }

$ run a.sn
    hi

on linux macos
--> b.sn a.sn

$ check b.sn --list
has one line of it
lacks a word
exits 1
```

`$` is `snacc`, or a program when it begins with `./`. `-->` makes a link, `on` keeps one step for these systems, and `no line end` stands behind a text that does not end its line. `has` and `lacks` are for an answer that is not the same each time. The version is `snacc VERSION` and each size `SIZE`. `--accept` writes what is answered now into the file: read it before it is landed.

## Tests that do not depend on time
The suite runs beside other work, so any step can take a thousand times as long as on an idle machine.

- Wait for an event: a message, a file that appears, a value that changes (`Shared.when`), a queue. A sleep before a step only hopes that the other side is there.
- To see that something did **not** happen, let what would do it wait for a file or a message that comes after the act under test. Then wait for one that was let live, and look.
- Where the limit is what is tested, give it only to the side that runs into it. Everybody else gets none, or an hour where there has to be one: a program that hangs is ended by the suite, which says so.
- When it has to be short on both sides (did it end in time?), try again with a longer limit, and fail when the longest one does not do.
- Expect no order that nobody promises: sort what comes, or make each wait for the one before.
- Count no signals: those that wait together arrive as one.
- Show that two things run at once by having each wait for the other, not by the clock.
- A test of yours is tried with `--guard` on two cores beside 40 busy loops, a few hundred times. Then break what it tests and see it fail.
