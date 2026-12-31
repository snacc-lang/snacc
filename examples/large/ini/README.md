# ini

A language server for INI files, built on [`packages/lsp`](../../../packages/lsp/README.md). It marks what is wrong, says what a key is under the pointer, completes and renames.

```sh
snacc build examples/large/ini --out ini
```

Then tell your editor to start `ini` for `.ini` files. In Neovim:

```lua
vim.lsp.config.ini = { cmd = { "/path/to/ini" }, filetypes = { "ini", "dosini" } }
vim.lsp.enable("ini")
```

A file has `[sections]`, lines of `key = value` or `key: value`, comments behind `;` or `#`, and `${key}` or `${section:key}` in a value, which is what a rename follows.

Read it in this order:

1. [main.sn](main.sn) is the program.
2. [server.sn](server.sn) is the protocol: the loop, what is asked and what is answered. Its test plays the editor, with the same package on the other end of the wire.
3. [ini.sn](ini.sn) reads a file, and remembers where each name is written.
