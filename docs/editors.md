# Editors

`snacc lsp` speaks the Language Server Protocol over its input and output. It needs no settings: the program of a file is the closest directory above it with a `main.sn`, or the file alone. It goes for the library too: its files stand in `~/.cache/snacc/library`.

| Feature | What it does |
|---|---|
| mistakes | one for each function, with what the refusal says to write as a quick fix |
| completion | what can stand where you type, also from modules that are not used yet, with their `use` |
| signature help, hover | what a call takes and which part is next; the definition and its comment |
| go to | definition, type, the types that fit an interface, references, call hierarchy |
| rename | everywhere at once, checked before it is made; a module takes its file along |
| inlay hints | the type behind a name that has none written, the parameter in front of a value |
| lenses | `run test` above each test, run by the server on the saved files |
| structure | outline, search through the program, folding, selection by syntax, exact colors |
| layout | of a file or a selection; `source.organizeImports` removes and adds `use` lines |

A debugger is not part of it.

## Neovim
From 0.11 on, copy `editors/neovim/snacc.lua` to `~/.config/nvim/plugin/`. It starts the server, shows hints and lenses (`grx` runs the test on a line) and puts imports in order on save.

## Helix
Add `editors/helix/languages.toml` to `~/.config/helix/languages.toml`. For inlay hints set `display-inlay-hints = true` under `[editor.lsp]` in `config.toml`. `hx --health snacc` says what it found.

## VS Code
`editors/vscode/` is an extension that starts the server and colors with the TextMate grammar. It is not published:

```sh
cp editors/textmate/snacc.tmLanguage.json editors/vscode/
(cd editors/vscode && npm install)
cp -r editors/vscode ~/.vscode/extensions/snacc
```

## Zed
Zed starts a language server only through an extension, and there is none yet. Its grammar would be `editors/tree-sitter`.

## Colors without the server
The server colors names exactly, once a program is right. The grammar in `editors/tree-sitter/` colors, folds and selects before that, and in half a program too. The [tree-sitter tool](https://tree-sitter.github.io) makes it, from the root of this repository:

```sh
(cd editors/tree-sitter && tree-sitter generate --js-runtime native)
tree-sitter build --output snacc.so editors/tree-sitter
```

| Editor | `snacc.so` goes to | `queries/` goes to | Then |
|---|---|---|---|
| Neovim | `~/.config/nvim/parser/` | `~/.config/nvim/queries/snacc/` | the line below in `init.lua` |
| Helix | `~/.config/helix/runtime/grammars/` | `~/.config/helix/runtime/queries/snacc/` | nothing |

```lua
vim.api.nvim_create_autocmd('FileType', { pattern = 'snacc', callback = function() vim.treesitter.start() end })
```

`editors/textmate/snacc.tmLanguage.json` is for what reads TextMate grammars, like VS Code. It knows words, strings, numbers, comments and calls.

`editors/chroma/snacc.xml` knows the same, for what colors with [Chroma](https://github.com/alecthomas/chroma): Forgejo, Gitea and Hugo. Chroma holds its languages in the binary, so those have to be built with it.

## Others
Start `snacc lsp` for files that end with `.sn`.

A program that is no editor asks `snacc check --json`. It says nothing and ends with 0 when all is right. Else it ends with 1 and says one object a line for each mistake, or for what the [checks](spec/checks.md) find: `level` is `error`, `warn` or `note`. `help` has what to write instead and where, and `rendered` is the text that `snacc check` prints for it. With `--open` the input is a JSON object from paths to texts, which go before the files of the directory. `snacc query names --json` says what each name stands for, one object a line, `snacc query complete --at main.sn:3:9 --json` what can stand there, and `snacc query call --at main.sn:3:9 --json` what the call around that place takes. All of them take the same options.
