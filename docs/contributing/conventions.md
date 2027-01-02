# Conventions

The rules for code, messages and pages of this repository. Those marked **[gate]** are checked by [the suite](../../tests/README.md), so `snacc run tests` fails when one is broken. Those marked **[review]** are for whoever reads a change. A rule that needs an exception is the wrong rule: change it here.

## Words
One word for each thing, in the code, the messages and the docs. A new thing gets a row before it gets a type.

| Word | Means | Not |
|---|---|---|
| name | what a program calls something | an identifier, a symbol |
| place | where a value stands, and can be borrowed or changed | a value |
| borrow | a reference that is alive, and what it points at | the reference itself |
| owner | the one place that gives a value's memory back | a name that only borrows it |
| move | a value changes its owner | a copy |
| refuse | the compiler does not accept a program | a program that panics |
| panic | a running program ends, with a code and a trace | an exit it chose |
| assertion | a line of a test that has to be `True` | a claim, an expectation |
| arm | `test => value` as a line of a block, `pattern => value` as a line of a match | a match |
| match | `value is { ... }`, all of it | an arm |
| form | the bytes of an instruction | the instruction |
| module | a file as `use` names it: `a/b` is its path, `a.b` how it is written | a package |
| site | where in the source a call or a check is written, as a trace names it | a place |

## Names
These hold for all code in snacc. A name that others see is read far from where it is written, so in `core` and `std` it has to say enough by itself.

- **[review]** A thing has its established technical name, in the shortest common form: `op`, `args`, `src`, `xor`, `atan2`. Of two names in use the short one wins: `zip`, not `interleave`. Never a plain word that paraphrases it. When Rust, Go and Zig agree on a name, that is the name.
- **[review]** Help, titles and doc comments say what a thing is in a few words, with no subject and no explanation of the obvious: `format source files`. A comment that repeats the code goes.
- **[gate]** What a function gives stands in its type and not in its name. A conversion is called after its result, `n.str()`, never `to_str` or `as_int`. That it may fail is said by `Option` and `Result`, never by `try_read` or `read_or_fail`.
- **[review]** `Option` where "it is none" is all there is to say, as of `big.Int.parse`. `Result` where the reader learns where or why, as of `date.Date.parse`.
- **[gate]** What starts with `is_`, `has_` or `can_` gives a `bool`.
- **[review]** A question reads as one: `is_missing()`, `has(key)`.
- **[review]** What changes a value is a verb, `xs.sort()`. What gives a new one is a participle, `xs.sorted()`.
- **[review]** Types are nouns for one thing, without decoration: `Map`, `Path`, never `MapType` or `PathManager`.
- **[gate]** A field has one word. Two are a group and what is in it, and the group is a record: `eval.steps` and `env.remove`, not `eval_steps` and `env_remove`. A question keeps its verb, `is_dir`.
- **[gate]** In `core` and `std` a name has at most two words, and one is better: the module already says the rest, `json.read` and not `json.read_json`.
- **[gate]** In `core` and `std` the same act has the same name everywhere:

| Name | Means | Not |
|---|---|---|
| `new` | makes an empty one, called on the type | `create`, `make`, `init` |
| `len` | how many there are | `length`, `size` |
| `count` | how many of them are what is asked for | `tally` |
| `get` | looks, and gives an `Option` | `lookup`, `fetch` |
| `find` | the first place where something stands, as an `Option` | `position`, `index_of` |
| `set` (changes) | puts a value under a key | `put`, `assign` |
| `push` and `pop` (changes) | adds and takes at the end | `append` |
| `add` (changes) | puts an item into something without an end, as a set. `add_new` also says whether it was new | `insert_new`, `include` |
| `remove` (changes) | takes out and gives what was there: an `Option` by key, a `bool` where there is only the key, the item by place | `delete`, `erase`, `discard` |
| `has` | whether it is in there | `contains`, `includes`, `exists` |
| `read` and `write` | bytes from something outside, and back | `save` |
| `from` | makes one out of something, called on the type. What a function computes of bytes is `of`, `crc32.of` | |
| `load` and `store` | the lanes of a `Simd` from a list, and back | |
| `parse` and `print` | from a string to a value, and back | `decode`, `deserialize`, `encode`, `serialize` |
| `str` | shows it to people | `string`, `text`, `format` |

## Where things are
| Directory | What is in it |
|---|---|
| `compiler/` | the compiler, by the stages of its work. `main.sn` reads the command, `compile.sn` has the stages in order, and `events.sn` is what they tell of themselves |
| `compiler/syntax/` | sources, tokens, parser, tree, the layout of `snacc format`, refusals as values |
| `compiler/check/` | names, types and borrows: `definitions/`, `names/`, `typing/`, `bodies/`. `explain/` says why something is refused, `parallel/` runs on all cores, `codes/` has a page for each code |
| `compiler/lint/` | what `snacc check` says of a program that is right |
| `compiler/generate/` | from the tree to steps: `bodies/`, `memory/`, `constants/`, `inline/`, `parallel/`, `debug/`, `program/` |
| `compiler/ir/` | the middle form in SSA and its passes: `build/`, `optimize/`, `loops/`, `lanes/`, `registers/` |
| `compiler/machine/` | from the form to machine code: `x86/`, `arm/` and `wasm/`, and in `executable/` where the parts of a program stand in its file, which `packages/object` writes |
| `compiler/confined/` | starts a program that may do nothing but compute, in a package of its own, since only such a one may use `raw` |
| `compiler/interpreter/` | what runs while compiling |
| `compiler/packages/` | finds the files of a program: its directory, its packages, the library |
| `compiler/commands/` | the commands, and what they show in `view/` |
| `compiler/editor/` | `snacc lsp` and completion |
| `library/` | `core` and `std` |
| `packages/` | packages that others add, a directory for each; they keep the rules of `library/` |
| `tests/` | `cases/` by hand, `random/` programs, `whole/` for what no case shows, `vectors/` of others, `rules/` for this page, `harness/` runs them: [the suite](../../tests/README.md) |
| `bench/` | the same programs in `snacc/`, `c/` and `rust/`, `std/` for the library, and `loop/` and `editor/` for how long somebody waits after a change |
| `examples/` | programs to read and run: `small/` ones of a single file, and `large/` ones |
| `editors/`, `release/` | files for editors, what makes a release, and `first.sh`, which fetches the compiler to start from |

## Structure
- **[gate]** A file of snacc has at most 500 lines, one of Markdown at most 160. Only the changelog may be longer.
- **[gate]** The compiler has at most 10 MB on every system. `snacc run release` refuses a larger one.
- **[gate]** A file is named after what it is about, never `util`, `common`, `misc`, `helpers`, `manager` or `shared`.
- **[gate]** A file uses every module that it names.
- **[gate]** `snacc check --strict` finds nothing in `compiler/`, `library/` and `packages/`.
- **[gate]** A function beside a type that takes one first is a method of it, so whoever has a value finds what can be done with it: `plain.method`. A function that says the same twice stands in one place: `plain.twice`.
- **[review]** Flags of which only some go together are one variant: `Input := Open | Ended | Failed(Error)`, not `is_over` and `is_failed`. What can be worked out from other fields is no field.
- **[review]** Text is read once, where it comes from outside. From there on a type says what it means, and nobody looks into a message, a path or a joined name again. What may be missing is an `Option`, not `""`.
- **[gate]** A decimal number with more than four digits has `_` in it: `100_000`.
- **[review]** A number shows what it is. A size is a product, `64 * 1024`, a time comes from `std.time`, `20 * time.millisecond`, and flags are hexadecimal, `0x80000`.
- **[gate]** An attribute stands above a definition, so that the line begins with the name. A field, a parameter or a variant can have it in front.
- **[gate]** Every file has the layout that `snacc format` gives: at most 100 characters on a line, and one item on each when they do not fit. Only a string can be longer.
- **[gate]** Comments behind lines of code that follow each other at one depth stand in one column, two spaces behind the longest of them: `snacc format` does it in a `.sn` file, and the code blocks of a page are written so.
- **[gate]** A right, which is a type of `std` with `drop` or a handle, has no field that others see.
- **[gate]** A public name of `core` and `std` has a comment in front of it that says what its name and types do not. Definitions of one line that follow each other without an empty line [share one](../tools/doc.md), and it has to fit all of them.
- **[gate]** A public file of `std` begins with what it is for, with an empty line behind it: `snacc doc` lists it with that.
- **[gate]** Each public function of a module of `std` has an example: a call in a `test` of the module, or below a heading with its name in a block marked `test` or a program with its `output` below.
- **[gate]** Only `compiler/syntax/dotted.sn` takes the path of a module apart or writes it with dots.
- **[gate]** Only `machine/target.sn` and the directory of a machine use it. Everything else speaks in the steps of `step.sn`, and asks `target`.
- **[gate]** In `core` and `std` only the files of `std/os/linux`, `std/os/windows` and `std/os/macos` know a system. Everything else uses `std.os`, `std.os.files` and so on.
- Files that belong together share a directory, never a prefix: `std/floats/log.sn`, not `std/floats_log.sn`.
- **[review]** A large type keeps its parts and its smallest functions. The rest stands in a directory of the same name, one file for each concern: `parser.sn` and `parser/`. A stage of the compiler is a directory, and its main file stands in it: `check/check.sn`.
- **[review]** Inline until the third caller. One home for each fact.

## Changes
- **[review]** A bug gets a case that shows it before it gets a fix. The fix goes where the cause is, on both sides.
- **[review]** A change of the language changes the pages about it, the suite and the compiler together, and waits for a [release](building.md#a-newer-first-compiler) when the compiler before it cannot build it.
- **[review]** After something big an independent reader tries to break it, without being told what to expect.

## Refusals
- **[review]** A refusal is a value with parts, never a finished string: what is wrong, the exact span, the causes, what helps.
- **[review]** Causes nest. Each has a span of its own and says why the level above holds, down to what the author wrote.
- **[review]** No level repeats another, or what its source line already shows. A level that adds nothing goes.
- **[review]** It names the types, names and numbers involved. "This cannot be used like this" is not a refusal.
- **[review]** The message names the problem first, in the established term: `cannot borrow`, `out of bounds`. It does not explain the language, and what to do instead goes into the help.
- **[review]** Whatever the author wrote or could write stands in backticks: a name, a type, a word, a sign.
- **[gate]** Help is the line as it can be written. The suite writes every one of them, and the refusal has to be gone then.

## Tests
- **[gate]** Every word of another language that `parser/habits.sn` knows has a case in `newcomers.test`.
- **[gate]** Only `view/screen.sn` prints what a command says.
- **[gate]** `examples/README.md` links to every program below `examples/`, and to none that is gone. A small one has at most 60 lines, and one of its first two says how to run it.
- **[gate]** Every rule of the gate has a control that breaks it on purpose. They stand together in `tests/rules/rules.sn`.
- **[gate]** Every check in [the list of checks](../tools/checks/all.md) has a case that it finds, and one that looks alike and that it leaves alone. The page has every check that `--list` has, with the same words.
- **[gate]** Every code of `compiler/check/codes/` has a case, and what each refusal says is recorded word for word in `tests/cases/said.txt`. `--accept` takes the new words, and the diff is read.
- **[review]** The whole gate takes under a minute and little memory. What grows without a limit is a bug of the test.
- **[gate]** No job of the suite takes more CPU time than 100 builds of the compiler: `tests/harness/budget.sn`.
- **[gate]** A test asks for port 0 and takes the one that it gets, since another program can have any other.
- **[gate]** The suite reads the clock only in `tests/harness/clock.sn`, so that no check judges the machine, and starts programs only in `tests/harness/program.sn` and below `tests/harness/program/`, which ends each that hangs. What a check writes goes below `by.top`, an empty directory for each.

## Names of the library
- **[review]** A name says what happens to the thing, not how the thing is built: `push` and `pop` are for an end, and a set has none, so it has `add`.
- **[review]** `new` makes an empty one and cannot fail. From a value it is `from`, from text it is `parse`.
- **[review]** What belongs to one value is its method.
- **[review]** A function in place of a value has `_by` in its name, also where the plain name is free: `find_by`, `count_by`.
- **[review]** `first` looks and `pop_first` takes, where the first is not the end that `pop` takes.
- **[review]** `keys()`, `values()` and `items()` lend, `list()` copies.
- **[review]** What people read, such as a size or a length of time, is written by `std.layout`.
- **[gate]** An old name stands in `compiler/syntax/parser/former.sn` until the version there, so that `snacc check --fix` writes the new one. With that version the table goes.

## Prose
- **[gate]** No dash but the hyphen and no arrow, outside code.
- **[review]** Plain sentences, the answer first. A comment says why, and only where the code cannot.
- **[gate]** Names that were given up do not come back, and no page points to notes that are not in this repository.
- **[gate]** A code that a page names exists, `language/refusals.md` links every page of codes, and the pages about commands name no option that is not there.
- **[review]** Pages are for people who use or change snacc. What only those who work on it now can understand stays out.

## Commits
- **[review]** One line in the conventional form, such as `fix(http): close a stream that was refused`.
