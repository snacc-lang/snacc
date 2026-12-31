# forage

Searches a directory for lines that match a pattern, as [ripgrep](https://github.com/BurntSushi/ripgrep) does, with its options and its output. It is written in snacc with nothing but the public part of `std`.

```
snacc build programs/forage --out bin/forage
bin/forage -n 'fn \w+' src
```

`forage --help` lists the options. What `rg` prints for the ones that are here, this prints too, byte for byte, with and without colors, and ends with the same 0, 1 or 2. `--json` gives the same messages, with a space behind each `:` and `,`. `--sort path` puts the files in an order.

## What is not here

| Left out | Instead |
|---|---|
| `-U`, matches over several lines | |
| `-P`, lookaround and backreferences | `std.regex` has neither, so every search is linear |
| `-z`, compressed files, `--pre` | `zcat a.gz \| forage x` |
| `-L`, following links | name the link |
| `--iglob`, `--encoding`, `-M`, `--trim`, `--passthru`, `--stats`, `--context-separator`, `--colors`, `--hyperlink-format`, `--files-from` | |
| a file with settings, `core.excludesFile` of git | `~/.config/git/ignore` is read |
| `--sort accessed` and `created` | `--sort modified` |

## What is different

- Mistakes are told in other words, and options that `rg` lets the last one win for are refused together, like `-l -c`.
- An option that takes one value is a mistake when it stands there twice. `rg` takes the last.
- The ignore rules above a path that goes through a symbolic link are those of the path as it is written.
- A file is held in memory as a whole, so one that is larger than the memory cannot be searched by its name. `forage x < file` reads it in pieces.
- The table of file types, `types.txt`, is shorter. `--type-list` shows it, and `--type-add` adds to it.
- The empty pattern with `-o` finds nothing inside of a character.

## How it goes

| File | Does |
|---|---|
| `options.sn`, `job.sn` | what is asked for, and what that comes to |
| `run.sn` | from the options to the exit code, with a world that a test can replace |
| `walk.sn`, `order.sn` | directories and files on several threads, as they come or in an order |
| `filter.sn`, `types.sn` | ignore rules, `-g` and `-t` |
| `worker.sn`, `text.sn` | one file: binary or not, UTF-16, pieces of a stream |
| `search.sn`, `pattern.sn`, `lanes.sn` | the lines that match, and those around them |
| `print.sn`, `events.sn` | lines for people, and `--json` |

All threads take their work from one stack, and put the directories that they find on it. Each keeps what one file gave until it is done with it, so files are never mixed.
