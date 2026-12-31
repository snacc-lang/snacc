# cheeks
Shows what fills a disk. A chipmunk carries its things in its cheeks.

```sh
snacc run examples/cheeks ~            # a view of the whole screen, ? shows the keys
snacc run examples/cheeks --tree ~     # the largest as a tree with bars, as without a terminal
snacc run examples/cheeks --json ~     # an object of JSON a line, for each file and directory
```

It counts the blocks that files take, or with `--apparent` their lengths. A file with several names counts once, at the first of them. `-x` stays on one file system. What could not be read is said, and then the exit code is 1.

`scan.sn` reads directories on all cores into the list of `tree.sn`. `state.sn` is what each key does, `view.sn` draws that, `screen.sn` does both in a terminal, and `print.sn` writes the tree and the JSON.
