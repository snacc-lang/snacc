# Editors

`snacc lsp` speaks the Language Server Protocol over its input and output. It shows what is wrong, one mistake for each function, says what can stand where you type, offers what a refusal says to write instead, and lays a file out. It knows for each name what it is, where it comes from and where else it stands, gives it another name everywhere, and colors it. That goes for the library too: its files stand in `~/.cache/snacc/library`. Inside of a call it shows what that takes, behind a name the type that nobody wrote, and it searches a program for what it defines. It goes to the type of a value, and from an interface to the types that fit it. A module that is not used yet is offered too, and comes with its `use`. `source.organizeImports` removes unused `use` lines and adds missing ones. A module renamed in the text takes its file along, and a file renamed in the editor its uses. It needs no settings: the program of a file is the closest directory above it with a `main.sn`, or the file alone.

## Neovim
From 0.11 on, in `init.lua`:

```lua
vim.filetype.add({ extension = { sn = 'snacc' } })
vim.lsp.config('snacc', { cmd = { 'snacc', 'lsp' }, filetypes = { 'snacc' }, root_markers = { 'main.sn' } })
vim.lsp.enable('snacc')
vim.lsp.inlay_hint.enable() -- the types that nobody wrote
```

Imports on save:

```lua
vim.api.nvim_create_autocmd('BufWritePre', {
  pattern = '*.sn',
  callback = function(event)
    local client = vim.lsp.get_clients({ bufnr = event.buf, name = 'snacc' })[1]
    if not client then return end
    local params = vim.lsp.util.make_range_params(0, client.offset_encoding)
    params.context = { only = { 'source.organizeImports' }, diagnostics = {} }
    local answer = client:request_sync('textDocument/codeAction', params, 1000, event.buf)
    for _, action in ipairs(answer and answer.result or {}) do
      vim.lsp.util.apply_workspace_edit(action.edit, client.offset_encoding)
    end
  end,
})
```

## Helix
In `languages.toml`:

```toml
[language-server.snacc]
command = "snacc"
args = ["lsp"]

[[language]]
name = "snacc"
scope = "source.snacc"
file-types = ["sn"]
roots = ["main.sn"]
comment-tokens = "//"
indent = { tab-width = 4, unit = "    " }
language-servers = ["snacc"]
auto-format = true
```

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
