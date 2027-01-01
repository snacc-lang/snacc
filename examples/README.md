# Examples

Programs to run, read and take apart. The ones in `small/` are a single file of at most 60 lines each, and the ones in `large/` are whole programs in several files.

If snacc is new to you, start with `greet.sn` and go down the first table, it gets a little harder with each row. The [tour](../docs/tour.md) shows the language itself in short pieces, and the [guide](../docs/guide/README.md) has short answers for everyday tasks.

Run them from the top of this repository. All of them have tests too, so `snacc test` works with the same paths:

```sh
snacc run examples/small/greet.sn ada grace
snacc test examples/small/greet.sn
```

## Small ones

| Program | Does | Shows |
|---|---|---|
| [greet.sn](small/greet.sn) | says hello to everybody you name | arguments, a function, a test |
| [words.sn](small/words.sn) | counts the words of a file, and shows the most frequent | reading a file, maps, sorting |
| [guess.sn](small/guess.sn) | thinks of a number, and you guess it | input line by line, variants and `is`, random numbers |
| [todo.sn](small/todo.sn) | keeps a to-do list in a JSON file | commands with `std.cli`, records as JSON, a made-up directory in a test |
| [rename.sn](small/rename.sn) | replaces a piece of every file name in a directory, once you say `--yes` | options, errors that stop a program before it does harm |
| [duplicates.sn](small/duplicates.sn) | finds files with the same content | walking directories, work on all cores |
| [fetch.sn](small/fetch.sn) | asks several addresses at once how they are | HTTP, many tasks that wait, a function inside of `main` |
| [board.sn](small/board.sn) | a message board in your browser | an HTTP server, HTML as values, data that tasks share |
| [chat.sn](small/chat.sn) | a chat over TCP | a server with a task for each connection, queues between tasks |

The first two lines of each say what it is and how to run it.

## Without an operating system

| Program | Is | Uses |
|---|---|---|
| [bare](bare) | a shell on the serial line of a machine with nothing else on it | `hardware`, `boards`, a timer and input by interrupt |

## Large ones

| Program | Is | Lines | Uses |
|---|---|---|---|
| [links](large/links) | a JSON API over a store, where writing takes a key | 160 | `http`, `json`, `tasks` |
| [drop](large/drop) | an upload service with limits on size, rate and connections | 210 | `http`, `fs` |
| [diary](large/diary) | a site where everybody signs in to a diary of their own | 230 | `http`, `html`, `argon2`, `tasks` |
| [pantry](large/pantry) | a file server with listings, Markdown pages, uploads and a login | 900 | `http`, `html`, `markdown`, `compress`, `tls` |
| [ini](large/ini) | a language server for INI files: errors, hover, completion, rename | 500 | `packages/lsp` |
| [cheeks](large/cheeks) | a viewer for what fills your disk, on the whole screen | 1,000 | `terminal`, `layout`, `tasks`, `fs` |
| [kv](large/kv) | a key-value server that speaks the protocol of Redis, with expiry, pub/sub and a log | 1,500 | `net`, `tasks`, `io`, `cli` |
| [ray](large/ray) | a ray tracer with scenes of TOML and meshes, into a PNG, also as WebAssembly | 900 | `lanes`, `parallel`, `tasks`, `toml` |
| [forage](large/forage) | a search tool with the options and the output of ripgrep | 2,200 | `regex`, `tasks`, `paths.ignore`, `bytes` |
| [nibble](large/nibble) | most of `jq`: a small language of its own, with a parser and all | 5,400 | `parallel`, `regex`, `maps`, `floats` |

Something to try with each:

```sh
LINKS_KEY=sesame snacc run examples/large/links         # then curl http://127.0.0.1:8080/links
DROP_KEY=sesame snacc run examples/large/drop           # then curl -T a.txt with the key, see its README
snacc run examples/large/diary                          # then open http://127.0.0.1:8080
snacc run examples/large/pantry docs                    # then open http://127.0.0.1:8080
snacc run examples/large/cheeks ~                       # ? shows the keys
snacc run examples/large/kv serve                       # then redis-cli, or `kv send get a`
snacc run examples/large/forage -n 'test "\w+' library  # every test that begins with a word
snacc run examples/large/ray                            # writes out.png
echo '[3, 4, 5]' | snacc run examples/large/nibble 'map(. * 2) | add'
```

Each has a README, which says what it can do and in which order to read its files.
