# forage

Searches a directory for lines that match a pattern, as [ripgrep](https://github.com/BurntSushi/ripgrep) does, with its options and its output. It is written in snacc with nothing but the public part of `std`.

```
snacc build examples/large/forage --out bin/forage
bin/forage -n 'fn \w+' src
```

`forage --help` lists the options. What `rg` prints for the ones that are here, this prints too, byte for byte, with and without colors, and ends with the same 0, 1 or 2. `--json` gives the same messages. `--sort path` puts the files in an order.

## What is not here

| Left out | Instead |
|---|---|
| `-U`, matches over several lines | |
| `-P`, lookaround and backreferences | `std.regex` has neither, so every search is linear |
| `-z`, compressed files, `--pre` | `zcat a.gz \| forage x` |
| `-L`, following links | name the link |
| `--encoding`, `-M`, `--trim`, `--passthru`, `--stats`, `--context-separator`, `--colors`, `--hyperlink-format`, `--files-from` | |
| a file with settings, `core.excludesFile` of git | `~/.config/git/ignore` is read |

## What is different

- Mistakes are told in other words.
- `-q` with `--json` prints nothing, where `rg` prints the last message.
- The ignore rules above a path that goes through a symbolic link are those of the path as it is written.
- A file is held in memory as a whole, so one that is larger than the memory cannot be searched by its name. `forage x < file` reads it in pieces.
- The table of file types, `types.txt`, is shorter. `--type-list` shows it, and `--type-add` adds to it.
- The empty pattern with `-o` finds nothing inside of a character.

## How it is built

| Read | For |
|---|---|
| `main.sn`, `options.sn`, `job.sn` | what is asked for, and what that comes to |
| `run.sn` | from the options to the exit code, with a world that a test can replace |
| `filter.sn`, `filter/` | which files count: ignore rules and `-g`, and in `types.sn` what `-t` knows |
| `search.sn`, `search/` | the lines that match and those around them, the `pattern.sn` they have to match, and what of a file is `text.sn` |
| `output/` | `print.sn` for people, `events.sn` for `--json` |
| `run/` | the threads: `walk.sn` finds files as they come, `order.sn` in an order, and `worker.sn` searches one after the other |

All threads take their work from one `tasks.Pool`, and put the directories that they find into it. Each keeps what one file gave until it is done with it, so files are never mixed.
