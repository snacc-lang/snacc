# Editors

`snacc lsp` is a language server (Language Server Protocol over stdin and stdout). It needs no settings. The program of a file is the closest directory above it with a `main.sn`, else the closest one with a `package.sn`, else the file alone. A file with a `main` of its own is alone as well. It also works for the library, whose files are in `~/.cache/snacc/library`.

| Feature | What it does |
|---|---|
| errors | one per function, with the suggested fix as a quick fix. The code opens [what it means](https://snacc.bar/manual/errors/) |
| completion | what can go where you type, also from modules you do not use yet, and behind `maps.` too, adding the `use`; the fields a call still takes, and the words that begin a line |
| signature help, hover | what a call takes and which argument is next; the definition and its comment |
| go to | definition, type, types that fit an interface, references, call hierarchy |
| rename | everywhere at once, checked first. Renaming a module renames its file |
| inlay hints | the type of a name without one written, the parameter of an argument |
| lenses | `run test` above each test, run by the server on the saved files |
| structure | outline, search across the program, folding, selection by syntax, exact colors |
| formatting | a file or selection. `source.organizeImports` adds and removes `use` lines |

While you are typing and a file cannot be read, colors, hints, outline and hover stay where the text has not changed. Rename and references ask the compiler and take nothing from before.

Over a generic function or method, hover shows it as written, and under that what its type parameters stand for at this place, as ``here: `T = int` ``.

## How fast it answers

The server keeps a second process that has your program as it was when it was right last. A question is answered by a copy of that process, which reads the files that changed and checks only the function that the answer is about. So an answer costs what that function costs, and hardly anything for the size of the program.

The whole program is checked again, which takes a second or more in a large one, when something outside of all functions changed: a signature, a type, a constant, a `use`, or a file that comes or goes. Until the program is right again, each question is then answered from the start. Warnings are looked for once you stop typing for a moment.

The kept process needs about as much memory as a build of your program, and there is only one. Windows cannot copy a process, so each answer there is worked out from the start. It is the same answer, and slower.

To write a language server of your own, there is the package [lsp](../../packages/lsp/README.md), which this one is built on.

## Neovim

From 0.11 on, copy `editors/neovim/snacc.lua` to `~/.config/nvim/plugin/`. It starts the server, shows hints and lenses (`grx` runs the test on a line) and sorts imports on save.

## Helix

Add `editors/helix/languages.toml` to `~/.config/helix/languages.toml`. For inlay hints set `display-inlay-hints = true` under `[editor.lsp]` in `config.toml`. `hx --health snacc` shows what it found.

## VS Code

The [extension](https://github.com/snacc-lang/vscode-snacc) starts the server and shows tests in the test view. It also runs and builds programs, and formats files when you save. It is in no store yet, so make it yourself:

```sh
git clone https://github.com/snacc-lang/vscode-snacc && cd vscode-snacc
pnpm install && pnpm package
code --install-extension snacc-*.vsix
```

## Zed

The [extension](https://github.com/snacc-lang/zed-snacc) starts the server, colors files, runs `main` and single tests with a button, and debugs them on Linux. It isn't in Zed's list yet, so Zed builds it from a folder, which needs Rust from [rustup](https://rustup.rs):

```sh
git clone https://github.com/snacc-lang/zed-snacc
```

Then run `zed: install dev extension` and pick that folder.

## Highlighting without the server

The server highlights names exactly once a program is correct. The grammar in `editors/tree-sitter/` also highlights, folds and selects before that, and in half a program. Build it with the [tree-sitter tool](https://tree-sitter.github.io) from the root of the repository:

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

`editors/textmate/snacc.tmLanguage.json` is for tools that read TextMate grammars, such as VS Code. It knows words, strings, numbers, comments, types and calls. `editors/chroma/snacc.xml` does the same for [Chroma](https://github.com/alecthomas/chroma), used by Forgejo, Gitea and Hugo. Chroma has its languages built in, so those have to be built with it.

## Other editors and tools

Start `snacc lsp` for files ending in `.sn`.

A program that is no editor can call `snacc check --json`. It prints nothing and exits with 0 when all is right. Else it exits with 1 and prints one object per line for each error or [check](checks.md) finding: `level` is `error`, `warn` or `note`, `help` says what to write instead and where, and `rendered` is the text `snacc check` prints. Each help has a `kind`: `import` when it changes what a file uses, which an editor does for all of them at once, else `change`. With `--open` the input is a JSON object from paths to texts, which override the files of the directory.

The queries `snacc query names --json`, `complete --at main.sn:3:9 --json` and `call --at main.sn:3:9 --json` return what each name stands for, what can go there and what the call around that place takes, one object per line. All take the same options. A name that is defined has its `detail`, what stands behind it on the first line, and a call has `spans`, the bytes of `says` where each of `takes` stands. The name that ends a `use` has `import`: the statement, its own part of it, what stands in front of the brackets, and the module with its file.
