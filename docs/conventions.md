# Conventions

Every rule stands here and nowhere else. **[gate]**: `python3 tests/gate.py` fails when it is broken. **[review]**: a reviewer refuses it. A rule that needs an exception is the wrong rule: change it here and say why in `decisions/`.

## Words
One word for each thing, in the code, the messages and the docs. A new thing gets a row before it gets a type.

| Word | Means | Not |
|---|---|---|
| name | what a program calls something | an identifier, a symbol |
| place | where a value stands, and can be lent or changed | a value |
| loan | a reference that is alive, and what it points at | the reference itself |
| owner | the one place that gives a value's memory back | a name that only lends it |
| move | a value changes its owner | a copy |
| refuse | the compiler does not accept a program | a program that stops |
| stop | a running program ends with a code | an exit it chose |
| claim | a line of a test that has to be `True` | an assertion, an expectation |
| arm | `test => value` as a line of a block | a choice |
| choice | one line of `is { ... }` | an arm |
| rule | instructions that can replace others, found and proved by the search | a convention |
| form | the bytes of an instruction | the instruction |
| contract | which registers are still read after an instruction | an interface |
| site | where in the source a call or a check is written, as a stopped program names it | a place |

## Names
These hold for all code in snacc. A name that others see is read far from where it is written, so in `core` and `std` it has to say enough by itself.

- **[gate]** Words are spelled out: `parameters`, `declaration`. `Int` and `Err` are the two exceptions, since every program has them on every page.
- **[gate]** What a function gives stands in its type and not in its name. A conversion is called after its result, `n.text()`, never `to_text` or `as_int`. That it may fail is said by `Option` and `Result`, never by `try_read` or `read_or_fail`.
- **[gate]** What starts with `is_`, `has_` or `can_` gives a `Bool`.
- **[review]** A question reads as one: `is_missing()`, `has(key)`.
- **[review]** What changes a value is a verb, `xs.sort!()`. What gives a new one is a participle, `xs.sorted()`.
- **[review]** Types are nouns for one thing, without decoration: `Map`, `Path`, never `MapType` or `PathManager`.
- **[gate]** In `core` and `std` a name has at most two words, and one is better: the module already says the rest, `json.read` and not `json.read_json`.
- **[gate]** In `core` and `std` the same act has the same name everywhere:

| Name | Means | Not |
|---|---|---|
| `new` | makes an empty one, called on the type | `create`, `make`, `init` |
| `size` | how many there are | `length`, `len`, `count` |
| `get` | looks, and gives an `Option` | `find`, `lookup`, `fetch` |
| `set!` | puts a value under a key | `insert!`, `put!`, `assign!` |
| `push!` and `pop!` | adds and takes at the end | `append!`, `add!` |
| `remove!` | takes out by key, and gives an `Option` | `delete!`, `erase!`, `discard!` |
| `has` | whether it is in there | `contains`, `includes`, `exists` |
| `read` and `write` | from bytes or text to a value, and back | `parse`, `load`, `decode`, `encode`, `serialize` |
| `text` | shows it to people | `string`, `show`, `format` |

## Structure
- **[gate]** A file of snacc has at most 300 lines, one of Python at most 400, one of Markdown at most 160, `HANDOFF.md` at most 40.
- **[gate]** A file is named after what it is about, never `util`, `common`, `misc`, `helpers`, `manager` or `shared`.
- **[gate]** A file uses every module that it names.
- **[gate]** Only `target.sn` and the folder of a machine name it. Everything else speaks in the steps of `step.sn`.
- **[review]** A large type keeps its parts and its smallest functions. The rest stands in a folder of the same name, one file for each concern: `check.sn` and `check/`.
- **[review]** Inline until the third caller. One home for each fact.

## Changes
- **[review]** A bug gets a case that shows it before it gets a fix. The fix goes where the cause is, on both sides.
- **[review]** A change of the language changes the spec, the suite, `reference/` and the compiler together.
- **[review]** After a change of code generation the suite also runs on what `search/contract.py` writes.
- **[review]** After something big an independent reader tries to break it, without being told what to expect.

## Refusals
- **[review]** A refusal is a value with parts, never a finished text: what is wrong, the exact span, the causes, what helps.
- **[review]** Causes nest. Each has a span of its own and says why the level above holds, down to what the author wrote.
- **[review]** No level repeats another, or what its source line already shows. A level that adds nothing goes.
- **[review]** It names the types, names and numbers involved. "This cannot be used like this" is not a refusal.
- **[gate]** Help is the line as it can be written. The suite writes every one of them, and the refusal has to be gone then.

## Tests
- **[gate]** Every word of another language that `parser/habits.sn` knows has a case in `newcomers.test`.
- **[gate]** Every rule of the gate has a control that breaks it on purpose.
- **[gate]** Every code of `spec/refusals.md` has a case, and what each refusal says is recorded word for word in `tests/suite/said.txt`. `SNAPSHOTS=overwrite` takes the new words, and the diff is read.
- **[review]** The whole gate takes under a minute and little memory. What grows without a limit is a bug of the test.

## Prose
- **[gate]** No dash but the hyphen and no arrow, outside code.
- **[review]** Plain sentences, the answer first. A comment says why, and only where the code cannot.

## Work
- **[review]** `jj`, one line for each commit, in the conventional form. Searches and long tests run on petal, never on the laptop.
