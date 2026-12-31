# cheeks
Shows what fills a disk. A chipmunk carries its things in its cheeks.

```sh
snacc run examples/large/cheeks ~            # a view of the whole screen, ? shows the keys
snacc run examples/large/cheeks --tree ~     # the largest as a tree with bars, as without a terminal
snacc run examples/large/cheeks --json ~     # an object of JSON a line, for each file and directory
```

It counts the blocks that files take, or with `--apparent` their lengths. A file with several names counts once, at the first of them. `-x` stays on one file system. What could not be read is said, and then the exit code is 1.

## How it is built

| Read | For |
|---|---|
| `main.sn` | the options, and which of the three ways to show it is taken |
| `tree.sn` | all that was read, in one list |
| `scan.sn` | fills that list, with directories read on all cores |
| `screen.sn` | the view in a terminal: keys in, pictures out |
| `screen/` | `state.sn` is what each key does, `view.sn` draws it |
| `print.sn` | the tree with bars, and the JSON |
