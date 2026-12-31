-- snacc for Neovim 0.11 and later: copy to ~/.config/nvim/plugin/snacc.lua.
-- The tree-sitter parser and queries are optional, see docs/tools/editors.md.
vim.filetype.add({ extension = { sn = 'snacc' } })
vim.lsp.config('snacc', {
  cmd = { 'snacc', 'lsp' },
  filetypes = { 'snacc' },
  root_markers = { 'main.sn', 'package.sn' },
})
vim.lsp.enable('snacc')

vim.api.nvim_create_autocmd('FileType', {
  pattern = 'snacc',
  callback = function(event)
    vim.bo[event.buf].commentstring = '// %s'
    vim.bo[event.buf].expandtab = true
    vim.bo[event.buf].shiftwidth = 4
    pcall(vim.treesitter.start, event.buf)
  end,
})

vim.api.nvim_create_autocmd('LspAttach', {
  callback = function(event)
    local client = vim.lsp.get_client_by_id(event.data.client_id)
    if not client or client.name ~= 'snacc' then return end
    vim.lsp.inlay_hint.enable(true, { bufnr = event.buf })
    -- "run test" above each test, taken with `grx` or `vim.lsp.codelens.run()`.
    if vim.lsp.codelens.enable then
      vim.lsp.codelens.enable(true, { bufnr = event.buf })
    else
      vim.api.nvim_create_autocmd({ 'BufEnter', 'BufWritePost', 'InsertLeave' }, {
        buffer = event.buf,
        callback = function() vim.lsp.codelens.refresh({ bufnr = event.buf }) end,
      })
      vim.lsp.codelens.refresh({ bufnr = event.buf })
    end
  end,
})

-- Imports in order on save.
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
