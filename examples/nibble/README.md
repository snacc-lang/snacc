# nibble
Reads JSON, runs a filter of [jq](https://jqlang.org/manual/) on it and prints what comes out.

```sh
snacc run examples/nibble '.items[] | select(.done) | .name' list.json
snacc run examples/nibble -r '.[] | [.id, .name] | @tsv' users.json
snacc build examples/nibble --out nibble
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

`lex.sn`, `parse.sn` and `parse/` read a filter into the nodes of `tree.sn`. `run.sn` runs them, handing each result on as soon as it is there, `run/single.sn` works out those that always give one result, and `paths.sn` is what `path` and assignment need. `read.sn` and `write.sn` are JSON in and out, `spread.sn` and `stream.sn` what is above, `builtins/` the functions, and `prelude.jq` those that are written in the language itself.
