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
| arm | `test => value` as a line of a block | a choice |
| choice | one line of `is { ... }` | an arm |
| rule | one piece of code that can replace another, proved | a convention |
| form | the bytes of an instruction | the instruction |
| contract | which registers are still read after an instruction | an interface |

## Structure
- **[gate]** A file of snacc has at most 300 lines, one of Python at most 400, one of Markdown at most 160, `HANDOFF.md` at most 40.
- **[gate]** A file is named after what it is about, never `util`, `common`, `misc`, `helpers`, `manager` or `shared`.
- **[gate]** A file uses every module that it names.
- **[gate]** Only the files of a target name its instructions. The generator files that still do are listed in the gate, and that list only gets shorter.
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
- **[gate]** Every rule of the gate has a control that breaks it on purpose.
- **[gate]** Every code of `spec/refusals.md` has a case, and what each refusal says is recorded word for word in `tests/suite/said.txt`. `SNAPSHOTS=overwrite` takes the new words, and the diff is read.
- **[review]** The whole gate takes under a minute and little memory. What grows without a limit is a bug of the test.

## Prose
- **[gate]** No dash but the hyphen and no arrow, outside code.
- **[review]** Plain sentences, the answer first. A comment says why, and only where the code cannot.

## Work
- **[review]** `jj`, one line for each commit, in the conventional form. Searches and long tests run on petal, never on the laptop.
