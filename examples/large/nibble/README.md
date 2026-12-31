# nibble
Reads JSON, runs a filter of [jq](https://jqlang.org/manual/) on it and prints what comes out.

```sh
snacc run examples/large/nibble '.items[] | select(.done) | .name' list.json
snacc run examples/large/nibble -r '.[] | [.id, .name] | @tsv' users.json
snacc build examples/large/nibble --out nibble
```

It has the paths, pipes and operators of jq, object and list construction, string interpolation and `@` formats, `if`, `try`, `reduce`, `foreach`, `label`, `def`, assignment and most builtins, and the options `-r -j -c -s -n -R -S -e -C -M -f --tab --indent --arg --argjson --slurpfile --rawfile --args --jsonargs --raw-output0`.

## Large inputs
- Many values, like JSON lines, are read and filtered on all cores, and printed in their order. `-J 1` keeps to one. A filter with `input`, `debug`, `stderr` or `halt`, `-s`, `-n`, `-R` and a terminal as the output go value by value.
- A filter that begins with `.[]`, `.items[]` or `.a.b[]` gets the items of that list one after the other, so the document need not fit into memory, and they are spread over the cores too.

## Where it differs from jq
- A wrong filter or an error of one is told like a refusal of the compiler, with the line of the filter and a mark. The words of the errors that a filter can `catch` are those of jq.
- No modules (`import`, `include`), no `--stream`, no `?//`, no dates beyond `now`, `todate` and `fromdate`, no `$__loc__` of a file, and regular expressions are those of `std.regex` (RE2), so without backreferences and lookaround.
- A list that streams has printed its first items when a mistake further on in the text is found. A member that stands twice counts the first time there, and elsewhere the last, as in jq.
- Numbers are floats of 64 bits. One that was read and not worked with is printed as it was written.

## How it is built

| Read | For |
|---|---|
| `main.sn`, `options.sn` | what is asked for, and from where the input comes |
| `json/` | a `value.sn`, `read.sn` and `write.sn` for text in and out, and `input.sn` for one value after the other |
| `tree.sn` | a filter as nodes, which the parser makes and the rest runs |
| `parse.sn`, `parse/` | from text to those nodes. `prelude.jq` has the functions that are written in the language itself |
| `run.sn`, `run/` | runs them and hands each result on at once. `single.sn` is for what always gives one result, `paths.sn` for `path` and assignment, `get.sn` and `ops.sn` for looking into values and calculating |
| `builtins.sn`, `builtins/` | the functions, by what they work on |
| `answer.sn`, `answer/` | one input to the bytes that are printed. `spread.sn` does that on all cores, `stream.sn` for documents larger than memory, and `report.sn` says what is wrong |
